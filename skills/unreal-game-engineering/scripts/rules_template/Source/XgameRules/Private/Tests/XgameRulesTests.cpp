#include "../XgameMatchImpl.h"
#if WITH_AUTOMATION_TESTS
#include "Async/ParallelFor.h"
#include "HAL/PlatformTime.h"
#include "Misc/AutomationTest.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"

/**
 * Whole matches without a window. Files go to Saved/Rules.
 *   Xgame.Rules.Match    bots play; what must always be true is checked after every step; the same seed gives the same match
 *   Xgame.Rules.Junk     people who send nonsense at any moment and leave when they like
 *   Xgame.Rules.Trace    writes whole matches as text, to compare two versions with compare_traces.py.   -RulesTraces=<n> -RulesSeed=<first>
 *   Xgame.Rules.Balance  many matches at once, a table with errors, and samples for compare_samples.py.   -RulesMatches=<n> -RulesTry="heavy.speed=5.5/dash.wait=2+dash.time=0.3"   + joins, / separates
 *   Xgame.Rules.Speed    what a step costs
 */
namespace Xgame::Test
{
	namespace
	{
		constexpr EAutomationTestFlags Flags = EAutomationTestFlags_ApplicationContextMask | EAutomationTestFlags::ProductFilter;
		int32 Arg(const TCHAR* Name, int32 Default) { FParse::Value(FCommandLine::Get(), Name, Default); return Default; }
		void Save(const FString& File, const FString& Text) { FFileHelper::SaveStringToFile(Text, *(FPaths::ProjectSavedDir() / TEXT("Rules") / File), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM); }

		/** What has to be true after every step, whatever players and bots do. Says who, where and when, or one needs a second run to understand it. */
		FString Broken(const FMatchImpl& M)
		{
			const auto Say = [&M](const FRunner& R, const TCHAR* What) { return FString::Printf(TEXT("%s: seat %d (%s) at %.2f %.2f, %d coins, stunned %.2f, dashing %.2f; seed %u, round %d, %.2f s left"), What, R.Seat, KindNames[int32(R.Kind)], R.Pos.X, R.Pos.Y, R.Coins, R.Stunned, R.Dashing, M.O.Seed, M.Round, M.Left); };
			for (const FRunner& R : M.Runners)
			{
				if (!FMath::IsFinite(R.Pos.X + R.Pos.Y + R.Face + R.Move.X + R.Move.Y)) { return Say(R, TEXT("a broken number")); }
				if (R.Pos.Size() > ArenaRadius) { return Say(R, TEXT("left the arena")); }
				if (R.Coins < 0 || R.Wins > M.Round) { return Say(R, TEXT("impossible belongings")); }
			}
			if (M.Runners.Num() > MaxSeats || M.Round > M.O.Rounds) { return FString::Printf(TEXT("%d seats, round %d; seed %u"), M.Runners.Num(), M.Round, M.O.Seed); }
			return FString();
		}

		struct FSeat { EKind Kind; int32 Place, Coins; };
		struct FResult { FString Problem, Trace; double Seconds = 0; int32 Bumps = 0; TArray<FSeat> Seats; };
		/** A whole match of bots. */
		FResult Play(const FMatchOptions& O, bool bTrace = false)
		{
			FResult R;
			FMatchImpl M(O);
			M.Command(M.AddPlayer(TEXT("Host"), true), { ECmd::Start });
			if (bTrace) { R.Trace += FString::Printf(TEXT("match %u\n"), O.Seed); }
			const double Longest = (O.TimeRound + O.TimeCountdown) * O.Rounds + 1;
			for (int32 Tick = 1; M.Phase != EPhase::Over && Tick < Longest * TickRate; ++Tick)
			{
				M.Tick();
				if (R.Problem = Broken(M); !R.Problem.IsEmpty()) { return R; }
				for (const FEvent& E : M.Events)
				{
					R.Bumps += E.Type == EEv::Bump;
					if (bTrace) { R.Trace += FString::Printf(TEXT("%d event %d seat %d other %d amount %d at %.7g %.7g\n"), Tick, int32(E.Type), E.Seat, E.Other, E.Amount, E.P.X, E.P.Y); }
				}
				if (bTrace && Tick % TickRate == 0) { for (const FRunner& U : M.Runners) { R.Trace += FString::Printf(TEXT("%d runner %d pos %.7g %.7g face %.7g coins %d\n"), Tick, U.Seat, U.Pos.X, U.Pos.Y, U.Face, U.Coins); } }
				M.EndFlush();
			}
			if (M.Phase != EPhase::Over) { R.Problem = FString::Printf(TEXT("seed %u never ends: round %d"), O.Seed, M.Round); return R; }
			R.Seconds = M.Now;
			for (const FRunner& U : M.Runners) { R.Seats.Add({ U.Kind, U.Place, U.Total }); }
			return R;
		}
		TArray<FResult> PlayMany(FAutomationTestBase& Test, int32 Matches, const FMatchOptions& Options)
		{
			TArray<FResult> Results;
			Results.SetNum(Matches);
			ParallelFor(Matches, [&](int32 I) { FMatchOptions O = Options; O.Seed += I; Results[I] = Play(O); }, EParallelForFlags::Unbalanced);
			for (const FResult& R : Results) { if (!R.Problem.IsEmpty()) { Test.AddError(R.Problem); } }
			return Results;
		}

		/** Mean and its standard error. A number without its error is not a result. */
		struct FMean
		{
			double N = 0, Sum = 0, Squares = 0;
			void Add(double X) { ++N; Sum += X; Squares += X * X; }
			double Mean() const { return N ? Sum / N : 0; }
			double Error() const { return N > 1 ? FMath::Sqrt(FMath::Max(0.0, Squares / N - Mean() * Mean()) / (N - 1)) : 0; }
		};
	}
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FXgameRulesMatch, "Xgame.Rules.Match", Xgame::Test::Flags)
bool FXgameRulesMatch::RunTest(const FString&)
{
	using namespace Xgame;
	using namespace Xgame::Test;
	for (int32 Seats = 2; Seats <= MaxSeats; ++Seats)
	{
		FMatchOptions O;
		O.Seats = Seats;
		O.Seed = 100 * Seats;
		for (const FResult& R : PlayMany(*this, 8, O))
		{
			TArray<int32> Places;
			for (const FSeat& S : R.Seats) { Places.Add(S.Place); }
			Places.Sort();
			for (int32 I = 0; I < Places.Num(); ++I) { TestEqual(TEXT("every place is given once"), Places[I], I + 1); }
		}
	}
	FMatchOptions O;
	const FString Once = Play(O, true).Trace, Again = Play(O, true).Trace;
	TestTrue(TEXT("the same seed gives the same match, to the last digit"), Once == Again);
	O.Seed = 2;
	TestTrue(TEXT("another seed gives another one"), Once != Play(O, true).Trace);
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FXgameRulesJunk, "Xgame.Rules.Junk", Xgame::Test::Flags)
bool FXgameRulesJunk::RunTest(const FString&)
{
	using namespace Xgame;
	using namespace Xgame::Test;
	for (uint32 Seed = 1; Seed <= 24; ++Seed)
	{
		FMatchOptions O;
		O.Seed = Seed;
		O.TimeRound = 10;
		FMatchImpl M(O);
		FRng Rng(Seed * 31);
		const int32 People = 1 + Rng.Below(MaxSeats);
		for (int32 I = 0; I < People; ++I) { M.AddPlayer(FString::ChrN(Rng.Below(40), TEXT('x')), false); }
		for (int32 Tick = 0; Tick < 60 * TickRate && M.Phase != EPhase::Over; ++Tick)
		{
			for (int32 I = 0; I < 3; ++I)
			{
				const float Wild[] = { 0, 1, -1, 1e30f, -1e-30f, NAN, INFINITY, -INFINITY };
				const FVector2f P(Wild[Rng.Below(UE_ARRAY_COUNT(Wild))], Rng() < 0.5 ? float(Rng() * 2 - 1) : Wild[Rng.Below(UE_ARRAY_COUNT(Wild))]);
				const uint8 Seat = uint8(Rng.Below(12)); // also seats that do not exist
				if (Tick > TickRate || Rng() < 0.02) { M.Command(Seat, { ECmd(Rng.Below(int32(ECmd::Count) + 3)), P }); }
				M.Input(Seat, { Rng() < 0.1 ? MAX_uint32 : uint32(Tick), P });
			}
			if (Rng() < 0.002) { M.RemovePlayer(uint8(Rng.Below(12))); }
			if (Rng() < 0.01) { TestTrue(TEXT("nobody joins a running match"), M.AddPlayer(TEXT("late"), false) == 0 || M.Phase == EPhase::Lobby); }
			M.Tick();
			if (const FString Problem = Broken(M); !Problem.IsEmpty()) { AddError(Problem); return false; }
			FSnapshot Out;
			M.Flush(uint8(Rng.Below(12)), Out);
			M.EndFlush();
		}
		if (M.Runners.IsEmpty()) { continue; } // everybody had left the lobby
		TestTrue(*FString::Printf(TEXT("the match with seed %u comes to its end"), Seed), M.Phase == EPhase::Over);
	}
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FXgameRulesTrace, "Xgame.Rules.Trace", Xgame::Test::Flags)
bool FXgameRulesTrace::RunTest(const FString&)
{
	using namespace Xgame;
	using namespace Xgame::Test;
	FString Text;
	for (int32 I = 0; I < Arg(TEXT("-RulesTraces="), 3); ++I) { FMatchOptions O; O.Seed = Arg(TEXT("-RulesSeed="), 1000) + I; Text += Play(O, true).Trace; }
	Save(TEXT("trace.txt"), Text);
	return !Text.IsEmpty();
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FXgameRulesBalance, "Xgame.Rules.Balance", Xgame::Test::Flags)
bool FXgameRulesBalance::RunTest(const FString&)
{
	using namespace Xgame;
	using namespace Xgame::Test;
	// "/" first in the list is the game as it is
	FString Try;
	FParse::Value(FCommandLine::Get(), TEXT("-RulesTry="), Try, false);
	TArray<FString> Variants;
	Try.ParseIntoArray(Variants, TEXT("/"));
	Variants.Insert(FString(), 0);
	for (int32 V = 0; V < Variants.Num(); ++V)
	{
		FMatchOptions O;
		O.Seed = Arg(TEXT("-RulesSeed="), 5000);
		if (const FString Unknown = Change(O.Numbers, Variants[V]); !Unknown.IsEmpty()) { AddError(TEXT("cannot read ") + Unknown); return false; }
		const TArray<FResult> Results = PlayMany(*this, Arg(TEXT("-RulesMatches="), 40), O);
		TMap<FString, FMean> Table;
		FString Samples;
		const auto Note = [&](const FString& What, double X) { Table.FindOrAdd(What).Add(X); Samples += FString::Printf(TEXT("%s %.6g\n"), *What, X); };
		for (const FResult& R : Results)
		{
			if (!R.Problem.IsEmpty()) { continue; }
			Note(TEXT("seconds"), R.Seconds);
			Note(TEXT("bumps"), R.Bumps);
			for (const FSeat& S : R.Seats)
			{
				const FString Kind = KindNames[int32(S.Kind)];
				Note(Kind + TEXT(".wins%"), S.Place == 1 ? 100 : 0);
				Note(Kind + TEXT(".coins"), S.Coins);
			}
		}
		Save(FString::Printf(TEXT("samples_%d.txt"), V), Samples);
		AddInfo(FString::Printf(TEXT("--- %s, %d matches (even would be %.1f %% wins)"), V ? *Variants[V] : TEXT("as it is"), Results.Num(), 100.0 / O.Seats));
		for (const auto& [What, M] : Table) { AddInfo(FString::Printf(TEXT("%-12s %8.2f +-%.2f"), *What, M.Mean(), M.Error())); }
	}
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FXgameRulesSpeed, "Xgame.Rules.Speed", Xgame::Test::Flags)
bool FXgameRulesSpeed::RunTest(const FString&)
{
	using namespace Xgame;
	using namespace Xgame::Test;
	FMatchOptions O;
	O.Seats = MaxSeats;
	FMatchImpl M(O);
	M.Command(M.AddPlayer(TEXT("Host"), true), { ECmd::Start });
	double Sum = 0, Worst = 0;
	int32 Steps = 0;
	for (; M.Phase != EPhase::Over; ++Steps)
	{
		const double Began = FPlatformTime::Seconds();
		M.Tick();
		const double Ms = (FPlatformTime::Seconds() - Began) * 1000;
		Sum += Ms;
		Worst = FMath::Max(Worst, Ms);
		M.EndFlush();
	}
	AddInfo(FString::Printf(TEXT("%d steps, %.4f ms each, worst %.4f"), Steps, Sum / Steps, Worst));
	TestTrue(TEXT("a step stays below 0.5 ms"), Sum / Steps < 0.5);
	return true;
}
#endif
