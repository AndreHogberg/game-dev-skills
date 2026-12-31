#pragma once
#include "XgameProtocol.h"

/** CONTRACT: how the rules are run. Solo, host and dedicated server all use exactly this. */
namespace Xgame
{
	struct FMatchOptions
	{
		uint32 Seed = 1;
		/** empty ones are filled with bots at the start */ int32 Seats = 6;
		int32 Rounds = 3;
		double TimeCountdown = 3, TimeRound = 40;
		FNumbers Numbers;
	};

	class XGAMERULES_API FMatch
	{
	public:
		explicit FMatch(const FMatchOptions& Options);
		~FMatch();
		FMatch(const FMatch&) = delete;
		FMatch& operator=(const FMatch&) = delete;

		/** Returns the seat (1..), or 0 when the match is full or running. The first player is the host. */
		uint8 AddPlayer(const FString& Name);
		/** In the lobby the seat becomes free. During the match a bot plays on. */
		void RemovePlayer(uint8 Seat);
		void Command(uint8 Seat, const FCommand& C);
		void Input(uint8 Seat, const FInput& I);
		/** One fixed step of 1 / TickRate seconds. */
		void Tick();
		/** What this player may know now. After Tick, once for each player; then EndFlush, also when nobody was flushed. */
		void Flush(uint8 Seat, FSnapshot& Out) const;
		void EndFlush();
	private:
		TUniquePtr<struct FMatchImpl> Impl;
	};
}
