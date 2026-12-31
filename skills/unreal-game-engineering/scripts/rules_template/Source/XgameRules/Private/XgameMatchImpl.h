#pragma once
#include "XgameMatch.h"
#include "XgameMath.h"

namespace Xgame
{
	inline constexpr double Step = 1.0 / TickRate;

	struct FRunner
	{
		uint8 Seat = 0;
		FString Name;
		bool bBot = false;
		EKind Kind = EKind::Quick;
		FVector2D Pos = FVector2D::ZeroVector, Move = FVector2D::ZeroVector, DashDir = FVector2D::ZeroVector;
		double Face = 0, Dashing = 0, DashIn = 0, Stunned = 0, Safe = 0;
		uint32 Seq = 0;
		int32 Coins = 0, Total = 0, Wins = 0, Place = 0;
		/** bots only: when to think again, and where to go */
		double Think = 0;
		FVector2D Goal = FVector2D::ZeroVector;
	};

	/** The match without its cover; tests of this module look inside. */
	struct FMatchImpl
	{
		explicit FMatchImpl(const FMatchOptions& Options);
		const FMatchOptions O;
		const FNumbers& N;
		/** the world; the minds of the bots; where coins appear. Apart, so that a cleverer bot does not move the coins */
		FRng Rng, BotRng, CoinRng;
		EPhase Phase = EPhase::Lobby;
		int32 Round = 0;
		double Now = 0, Left = 0, CoinIn = 0;
		TArray<FRunner> Runners;
		TArray<FVector2D> Coins;
		TArray<FEvent> Events;

		FRunner* Find(uint8 Seat) { return Runners.FindByPredicate([Seat](const FRunner& R) { return R.Seat == Seat; }); }
		uint8 AddPlayer(const FString& Name, bool bBot);
		void RemovePlayer(uint8 Seat);
		void Command(uint8 Seat, const FCommand& C);
		void Input(uint8 Seat, const FInput& I);
		void Tick();
		void Flush(uint8 Seat, FSnapshot& Out) const;
		void EndFlush() { Events.Reset(); }

	private:
		void Start();
		void BeginRound();
		void StepRound();
		void EndRound();
		void Finish();
		void Bump(FRunner& By, FRunner& Who);
		void PickUp();
	};

	/** Decides for a bot. It only uses what a player sees, and acts through Input and Command like a player. */
	void BotThink(FMatchImpl& M, FRunner& Me);
}
