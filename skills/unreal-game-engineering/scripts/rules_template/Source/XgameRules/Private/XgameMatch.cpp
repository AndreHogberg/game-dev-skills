#include "XgameMatch.h"
#include "XgameMatchImpl.h"

namespace Xgame
{
	FMatchImpl::FMatchImpl(const FMatchOptions& Options) : O(Options), N(O.Numbers), Rng(O.Seed), BotRng(O.Seed ^ 0x9e3779b9u), CoinRng(O.Seed) {}

	uint8 FMatchImpl::AddPlayer(const FString& Name, bool bBot)
	{
		if (Phase != EPhase::Lobby || Runners.Num() >= MaxSeats) { return 0; }
		uint8 Seat = 1;
		while (Find(Seat)) { ++Seat; }
		FRunner& R = Runners.AddDefaulted_GetRef();
		R.Seat = Seat;
		R.Name = Name.TrimStartAndEnd().Left(16);
		R.bBot = bBot;
		return Seat;
	}
	void FMatchImpl::RemovePlayer(uint8 Seat)
	{
		if (Phase == EPhase::Lobby) { Runners.RemoveAll([Seat](const FRunner& R) { return R.Seat == Seat; }); }
		else if (FRunner* R = Find(Seat)) { R->bBot = true; }
	}

	/** Everything that arrives here may come from a hostile computer: unknown seats, wrong moments, infinite numbers. */
	void FMatchImpl::Command(uint8 Seat, const FCommand& C)
	{
		FRunner* R = Find(Seat);
		if (!R) { return; }
		switch (C.Type)
		{
		case ECmd::Start:
			if (Phase == EPhase::Lobby && R == &Runners[0]) { Start(); }
			break;
		case ECmd::Dash:
		{
			FVector2D Dir = FVector2D(C.P).GetSafeNormal();
			if (Dir.IsZero()) { Dir = FVector2D(FMath::Cos(R->Face), FMath::Sin(R->Face)); } // somebody who stands still and presses the button expects something to happen
			if (Phase != EPhase::Round || R->DashIn > Eps || R->Stunned > Eps || Dir.ContainsNaN()) { return; }
			R->DashDir = Dir;
			R->Dashing = N.DashTime;
			R->DashIn = N.DashWait;
			FEvent& E = Events.AddDefaulted_GetRef();
			E.Type = EEv::Dash; E.Seat = Seat; E.P = FVector2f(R->Pos); E.Time = float(N.DashTime);
			break;
		}
		default: break;
		}
	}
	void FMatchImpl::Input(uint8 Seat, const FInput& I)
	{
		FRunner* R = Find(Seat);
		if (!R || I.Move.ContainsNaN() || (I.Seq <= R->Seq && !R->bBot)) { return; }
		R->Seq = I.Seq;
		R->Move = FVector2D(I.Move).GetClampedToMaxSize(1);
	}

	void FMatchImpl::Start()
	{
		while (Runners.Num() < FMath::Clamp(O.Seats, 2, MaxSeats)) { AddPlayer(FString::Printf(TEXT("Bot %d"), Runners.Num() + 1), true); }
		TArray<EKind> Kinds;
		for (int32 I = 0; I < Runners.Num(); ++I) { Kinds.Add(EKind(I % int32(EKind::Count))); }
		Rng.Shuffle(Kinds);
		for (int32 I = 0; I < Runners.Num(); ++I) { Runners[I].Kind = Kinds[I]; }
		BeginRound();
	}
	void FMatchImpl::BeginRound()
	{
		++Round;
		Phase = EPhase::Countdown;
		Left = O.TimeCountdown;
		// from seed and round alone: whatever happened before, everybody who plays this seed gets the same coins in this round
		CoinRng = FRng(O.Seed + uint32(Round) * 7919u);
		Coins.Reset();
		CoinIn = 0;
		const double Turn = Rng() * UE_DOUBLE_TWO_PI;
		for (int32 I = 0; I < Runners.Num(); ++I)
		{
			FRunner& R = Runners[I];
			R.Face = Turn + UE_DOUBLE_TWO_PI * I / Runners.Num();
			R.Pos = FVector2D(FMath::Cos(R.Face), FMath::Sin(R.Face)) * (ArenaRadius * 0.7);
			R.Move = FVector2D::ZeroVector;
			R.Coins = 0;
			R.Dashing = R.DashIn = R.Stunned = R.Safe = R.Think = 0;
		}
	}
	void FMatchImpl::EndRound()
	{
		int32 Best = 1; // nobody wins a round without a coin
		for (const FRunner& R : Runners) { Best = FMath::Max(Best, R.Coins); }
		for (FRunner& R : Runners) { R.Total += R.Coins; R.Wins += R.Coins == Best; }
		if (Round >= O.Rounds) { Finish(); } else { BeginRound(); }
	}
	void FMatchImpl::Finish()
	{
		Phase = EPhase::Over;
		Left = 0;
		// a lot decides what is still equal, not the seat: otherwise the host would win every tie
		TArray<FRunner*> Order;
		for (FRunner& R : Runners) { Order.Add(&R); }
		Rng.Shuffle(Order);
		Order.StableSort([](const FRunner& A, const FRunner& B) { return A.Wins != B.Wins ? A.Wins > B.Wins : A.Total > B.Total; });
		for (int32 I = 0; I < Order.Num(); ++I) { Order[I]->Place = I + 1; }
	}

	void FMatchImpl::Tick()
	{
		if (Phase == EPhase::Lobby || Phase == EPhase::Over) { return; }
		Now += Step;
		Left -= Step;
		if (Phase == EPhase::Round) { StepRound(); }
		if (Left > Eps) { return; }
		if (Phase == EPhase::Round) { EndRound(); }
		else { Phase = EPhase::Round; Left = O.TimeRound; }
	}
	void FMatchImpl::StepRound()
	{
		for (FRunner& R : Runners) { if (R.bBot) { BotThink(*this, R); } }
		for (FRunner& R : Runners)
		{
			for (double* Time : { &R.Dashing, &R.DashIn, &R.Stunned, &R.Safe }) { *Time = FMath::Max(0.0, *Time - Step); }
			const bool bDashing = R.Dashing > Eps;
			const FVector2D Way = R.Stunned > Eps ? FVector2D::ZeroVector : bDashing ? R.DashDir * N.DashFactor : R.Move;
			if (Way.IsZero()) { continue; }
			R.Face = FMath::Atan2(Way.Y, Way.X);
			R.Pos = (R.Pos + Way * (N.Speed[int32(R.Kind)] * Step)).GetClampedToMaxSize(ArenaRadius - N.Radius[int32(R.Kind)]);
		}
		for (FRunner& By : Runners)
		{
			if (By.Dashing <= Eps) { continue; }
			for (FRunner& Who : Runners)
			{
				if (&Who != &By && Who.Safe <= Eps && FVector2D::Distance(By.Pos, Who.Pos) < N.Radius[int32(By.Kind)] + N.Radius[int32(Who.Kind)]) { Bump(By, Who); }
			}
		}
		PickUp();
		CoinIn -= Step;
		if (CoinIn <= Eps)
		{
			const FVector2D At = CoinRng.InDisc(ArenaRadius - 1); // drawn even when there are too many, so that the later ones stay where they are
			if (Coins.Num() < N.CoinsMax) { Coins.Add(At); }
			CoinIn += N.CoinEvery;
		}
	}
	void FMatchImpl::Bump(FRunner& By, FRunner& Who)
	{
		const int32 Lost = FMath::Min(Who.Coins, FMath::RoundToInt32(N.Drop[int32(By.Kind)]));
		Who.Coins -= Lost;
		Who.Stunned = N.Stun;
		Who.Dashing = 0;
		Who.Safe = N.Safe;
		for (int32 I = 0; I < Lost; ++I) { Coins.Add((Who.Pos + Rng.InDisc(3)).GetClampedToMaxSize(ArenaRadius - 1)); }
		FEvent& E = Events.AddDefaulted_GetRef();
		E.Type = EEv::Bump; E.Seat = Who.Seat; E.Other = By.Seat; E.Amount = Lost; E.P = FVector2f(Who.Pos);
	}
	void FMatchImpl::PickUp()
	{
		for (int32 I = Coins.Num() - 1; I >= 0; --I)
		{
			// the nearest one gets it. "The first in the list" would favour seat 1 in every race for a coin
			FRunner* Best = nullptr;
			double Near = 0;
			for (FRunner& R : Runners)
			{
				const double Gap = FVector2D::Distance(R.Pos, Coins[I]) - N.Radius[int32(R.Kind)];
				if (R.Stunned <= Eps && Gap < Near) { Near = Gap; Best = &R; }
			}
			if (!Best) { continue; }
			++Best->Coins;
			FEvent& E = Events.AddDefaulted_GetRef();
			E.Type = EEv::Coin; E.Seat = Best->Seat; E.Amount = Best->Coins; E.P = FVector2f(Coins[I]);
			Coins.RemoveAt(I);
		}
	}

	void FMatchImpl::Flush(uint8 Seat, FSnapshot& Out) const
	{
		Out = FSnapshot();
		const FRunner* Me = Runners.FindByPredicate([Seat](const FRunner& R) { return R.Seat == Seat; });
		if (!Me) { return; }
		Out.Time = Now;
		Out.Phase = Phase;
		Out.Round = Round;
		Out.Left = float(FMath::Max(0.0, Left));
		Out.DashIn = float(Me->DashIn);
		Out.Events = Events;
		for (const FVector2D& C : Coins) { Out.Coins.Add(FVector2f(C)); }
		for (const FRunner& R : Runners)
		{
			FRunnerRow& Row = Out.Runners.AddDefaulted_GetRef();
			Row.Seat = R.Seat; Row.Kind = R.Kind; Row.Pos = FVector2f(R.Pos); Row.Face = float(R.Face); Row.Coins = R.Coins; Row.Wins = R.Wins; Row.Place = R.Place;
			Row.bDashing = R.Dashing > Eps; Row.bStunned = R.Stunned > Eps;
		}
	}

	FMatch::FMatch(const FMatchOptions& Options) : Impl(MakeUnique<FMatchImpl>(Options)) {}
	FMatch::~FMatch() = default;
	uint8 FMatch::AddPlayer(const FString& Name) { return Impl->AddPlayer(Name, false); }
	void FMatch::RemovePlayer(uint8 Seat) { Impl->RemovePlayer(Seat); }
	// from outside only for seats that a person holds; the bots use the same two functions from inside
	void FMatch::Command(uint8 Seat, const FCommand& C) { if (const FRunner* R = Impl->Find(Seat); R && !R->bBot) { Impl->Command(Seat, C); } }
	void FMatch::Input(uint8 Seat, const FInput& I) { if (const FRunner* R = Impl->Find(Seat); R && !R->bBot) { Impl->Input(Seat, I); } }
	void FMatch::Tick() { Impl->Tick(); }
	void FMatch::Flush(uint8 Seat, FSnapshot& Out) const { Impl->Flush(Seat, Out); }
	void FMatch::EndFlush() { Impl->EndFlush(); }
}
