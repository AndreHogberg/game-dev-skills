#include "XgameGameMode.h"
#include "Camera/CameraActor.h"
#include "DrawDebugHelpers.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "InputKeyEventArgs.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "UnrealClient.h"

DEFINE_LOG_CATEGORY_STATIC(LogXgame, Log, All);

namespace
{
	constexpr double Cm = 100; // the rules count in metres
	FVector At(const FVector2f& P) { return FVector(P.X * Cm, P.Y * Cm, 0); }
}

AXgameGameMode::AXgameGameMode() { PrimaryActorTick.bCanEverTick = true; }

void AXgameGameMode::BeginPlay()
{
	Super::BeginPlay();
	Xgame::FMatchOptions O;
	O.Seed = FPlatformTime::Cycles();
	// switches like these are worth more than they look: they let a script jump to any moment and take a picture of it
	FParse::Value(FCommandLine::Get(), TEXT("-Seed="), O.Seed);
	FParse::Value(FCommandLine::Get(), TEXT("-RoundTime="), O.TimeRound);
	const auto List = [](const TCHAR* Switch)
	{
		FString Text;
		FParse::Value(FCommandLine::Get(), Switch, Text, false);
		TArray<FString> Parts;
		Text.ParseIntoArray(Parts, TEXT(","));
		return Parts;
	};
	for (const FString& T : List(TEXT("-ShotAt="))) { ShotsAt.Add(FCString::Atod(*T)); }
	for (const FString& T : List(TEXT("-Keys=")))
	{
		TArray<FString> Words;
		T.ParseIntoArray(Words, TEXT(":"));
		auto& [When, Keys] = Script.AddDefaulted_GetRef();
		When = Words.Num() ? FCString::Atod(*Words[0]) : 0;
		TArray<FString> Names;
		if (Words.Num() > 1) { Words[1].ParseIntoArray(Names, TEXT("+")); }
		for (const FString& N : Names) { if (const FKey Key(*N); Key.IsValid()) { Keys.Add(Key); } else { UE_LOG(LogXgame, Error, TEXT("-Keys: there is no key '%s'"), *N); } }
	}
	Match = MakeUnique<Xgame::FMatch>(O);
	Me = Match->AddPlayer(TEXT("Player"));
	Match->Command(Me, { Xgame::ECmd::Start });
	if (FParse::Param(FCommandLine::Get(), TEXT("Autoplay"))) { Match->RemovePlayer(Me); } // a bot plays on
}

void AXgameGameMode::HoldKeys()
{
	APlayerController* Player = GetWorld()->GetFirstPlayerController();
	while (Player && !Script.IsEmpty() && Next.Time >= Script[0].Key)
	{
		const TArray<FKey> Wanted = Script[0].Value;
		Script.RemoveAt(0);
		for (const FKey& K : Held) { if (!Wanted.Contains(K)) { Player->InputKey(FInputKeyEventArgs::CreateSimulated(K, IE_Released, 0)); } }
		for (const FKey& K : Wanted) { if (!Held.Contains(K)) { Player->InputKey(FInputKeyEventArgs::CreateSimulated(K, IE_Pressed, 1)); } }
		Held = Wanted;
		const FString Names = FString::JoinBy(Held, TEXT("+"), [](const FKey& K) { return K.ToString(); });
		for (const Xgame::FRunnerRow& R : Next.Runners) { if (R.Seat == Me) { UE_LOG(LogXgame, Display, TEXT("%.2f s: you are at %.2f %.2f with %d coins, now holding [%s]"), Next.Time, R.Pos.X, R.Pos.Y, R.Coins, *Names); } }
	}
}

void AXgameGameMode::ReadKeys()
{
	const APlayerController* Player = GetWorld()->GetFirstPlayerController();
	if (!Player) { return; }
	const auto Axis = [Player](const FKey& Up, const FKey& Down) { return float(Player->IsInputKeyDown(Up)) - float(Player->IsInputKeyDown(Down)); };
	const FVector2f Move(Axis(EKeys::W, EKeys::S), Axis(EKeys::D, EKeys::A));
	Match->Input(Me, { ++Seq, Move });
	if (Player->WasInputKeyJustPressed(EKeys::SpaceBar)) { Match->Command(Me, { Xgame::ECmd::Dash, Move }); }
}

void AXgameGameMode::Tick(float Delta)
{
	Super::Tick(Delta);
	if (!Match) { return; }
	HoldKeys();
	ReadKeys();
	// a hitch must not become a long catching up: better lose the time
	Behind = FMath::Min(Behind + Delta, 0.25);
	constexpr double Step = 1.0 / Xgame::TickRate;
	while (Behind >= Step)
	{
		Behind -= Step;
		Last = MoveTemp(Next);
		Match->Tick();
		Match->Flush(Me, Next);
		Match->EndFlush();
		for (const Xgame::FEvent& E : Next.Events) { Show(E); } // in here: after the loop, the events of all but the last step of a slow frame would be lost
		if (Next.Phase == Xgame::EPhase::Over && Last.Phase != Xgame::EPhase::Over)
		{
			for (const Xgame::FRunnerRow& R : Next.Runners) { if (R.Place == 1) { UE_LOG(LogXgame, Display, TEXT("match over after %.1f s, seat %d wins"), Next.Time, R.Seat); } }
		}
	}
	if (!ShotsAt.IsEmpty() && Next.Time >= ShotsAt[0])
	{
		FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / FString::Printf(TEXT("Rules/shot_%03d.png"), FMath::RoundToInt32(ShotsAt[0])), false, false);
		ShotsAt.RemoveAt(0);
	}
	// what moves is drawn between the last two steps, so 30 steps look smooth at any frame rate
	const float Alpha = float(Behind / Step);
	for (const Xgame::FRunnerRow& R : Next.Runners)
	{
		const Xgame::FRunnerRow* Was = Last.Runners.FindByPredicate([&R](const Xgame::FRunnerRow& It) { return It.Seat == R.Seat; });
		const bool bJumped = !Was || FVector2f::Distance(Was->Pos, R.Pos) > 3; // put somewhere else, not run there
		const FVector P = At(bJumped ? R.Pos : FMath::Lerp(Was->Pos, R.Pos, Alpha));
		DrawDebugSphere(GetWorld(), P, R.Kind == Xgame::EKind::Heavy ? 70 : 45, 12, R.bStunned ? FColor::Silver : R.Seat == Me ? FColor::Green : FColor::Orange, false, -1, 0, R.bDashing ? 12 : 4);
		DrawDebugDirectionalArrow(GetWorld(), P, P + FVector(FMath::Cos(R.Face), FMath::Sin(R.Face), 0) * 150, 60, FColor::White, false, -1, 0, 4);
	}
	for (const FVector2f& C : Next.Coins) { DrawDebugSphere(GetWorld(), At(C), 25, 8, FColor::Yellow, false, -1, 0, 4); }
	DrawDebugCircle(GetWorld(), FVector::ZeroVector, Xgame::ArenaRadius * Cm, 64, FColor::White, false, -1, 0, 6, FVector::ForwardVector, FVector::RightVector, false);
	if (APlayerController* Player = GetWorld()->GetFirstPlayerController(); Player && !Cast<ACameraActor>(Player->GetViewTarget()))
	{
		Player->SetViewTarget(GetWorld()->SpawnActor<ACameraActor>(FVector(0, 0, 45 * Cm), FRotator(-90, 0, 0)));
	}
}

void AXgameGameMode::Show(const Xgame::FEvent& E)
{
	// effects and sounds belong here: once, at the place and time the rules say
	if (E.Seat == Me && E.Type == Xgame::EEv::Coin) { UE_LOG(LogXgame, Display, TEXT("%.2f s: you picked up a coin, %d now"), Next.Time, E.Amount); }
	if (E.Seat == Me && E.Type == Xgame::EEv::Dash) { UE_LOG(LogXgame, Display, TEXT("%.2f s: you dash"), Next.Time); }
	if (E.Type == Xgame::EEv::Bump && (E.Seat == Me || E.Other == Me)) { UE_LOG(LogXgame, Display, TEXT("%.2f s: seat %d bumps seat %d, %d coins fall out"), Next.Time, E.Other, E.Seat, E.Amount); }
	if (E.Type == Xgame::EEv::Bump) { DrawDebugSphere(GetWorld(), At(E.P), 120, 12, FColor::Red, false, 0.4f, 0, 6); }
}
