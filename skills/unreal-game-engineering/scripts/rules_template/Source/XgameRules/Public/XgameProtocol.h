#pragma once
#include "XgameNumbers.h"

/**
 * CONTRACT between the rules and everybody else (view, sound, interface, network). Adding at the end is free. Renaming, removing,
 * reordering or giving a field another meaning is not: ask everybody who reads it first.
 * Units: metres, seconds, radians. The ground is X/Y. An angle of 0 looks along +X.
 *
 * The example game: runners collect coins in a round arena. A dash knocks coins out of whoever it hits. Most coins win the round, most rounds win the match.
 */
namespace Xgame
{
	inline constexpr int32 TickRate = 30;
	inline constexpr int32 MaxSeats = 8;
	inline constexpr float ArenaRadius = 18.f;

	enum class EPhase : uint8 { Lobby, Countdown, Round, Over };

	/** Things that happen once. Everything that lasts is state in FSnapshot, so that somebody who comes late or misses a packet sees it too. */
	enum class EEv : uint8
	{
		Coin, // Seat picked up a coin. P = where, Amount = coins carried now
		Dash, // Seat. P = from where, Time = seconds it will last
		Bump, // Seat was hit by Other. P = where, Amount = coins that fell out (0 = had none)
	};
	struct FEvent { EEv Type = EEv::Coin; uint8 Seat = 0; uint8 Other = 0; int32 Amount = 0; FVector2f P = FVector2f::ZeroVector; float Time = 0.f; };

	struct FRunnerRow
	{
		uint8 Seat = 0; EKind Kind = EKind::Quick; FVector2f Pos = FVector2f::ZeroVector; float Face = 0.f; int32 Coins = 0; int32 Wins = 0;
		/** 1 = won the match; 0 while it is not over */ int32 Place = 0; bool bDashing = false; bool bStunned = false;
	};
	struct FSnapshot
	{
		/** seconds of simulated time */ double Time = 0; EPhase Phase = EPhase::Lobby; int32 Round = 0; /** seconds until this phase ends, 0 = no limit */ float Left = 0.f;
		TArray<FRunnerRow> Runners; TArray<FVector2f> Coins; TArray<FEvent> Events;
		/** only about the receiving player: seconds until the next dash, 0 = ready */ float DashIn = 0.f;
	};

	/** Held down, sent every frame, may get lost. */
	struct FInput { /** counts up; older ones than the last are ignored */ uint32 Seq = 0; /** length 0 to 1 */ FVector2f Move = FVector2f::ZeroVector; };
	/** Pressed once, has to arrive. */
	enum class ECmd : uint8 { /** host only, in the lobby */ Start, /** P = direction, zero = the way you face */ Dash, Count };
	struct FCommand { ECmd Type = ECmd::Start; FVector2f P = FVector2f::ZeroVector; };
}
