#pragma once
#include "GameFramework/GameModeBase.h"
#include "XgameMatch.h"
#include "XgameGameMode.generated.h"

/**
 * The smallest possible view: runs the rules in fixed steps and draws them with debug shapes. W A S D to run, space to dash.
 * Switches for scripts: -Seed=7  -RoundTime=10  -Autoplay (a bot plays for you)  -ShotAt=5,20 (pictures at these seconds of the match, in Saved/Rules)
 *   -Keys=4:W,6:W+D,7:SpaceBar,8:   plays by hand without a hand: from second 4 of the match W is held, from 6 W and D, ... from 8 nothing. Names as in EKeys.
 *   They go through the engine's own input, so this tests the keys too, which -Autoplay does not. The log says where you were at each change.
 * It shows the pattern, not the final place: a network game keeps the match on the host and gives every client only snapshots.
 */
UCLASS()
class AXgameGameMode : public AGameModeBase
{
	GENERATED_BODY()
public:
	AXgameGameMode();
	virtual void BeginPlay() override;
	virtual void Tick(float Delta) override;

private:
	void HoldKeys();
	void ReadKeys();
	void Show(const Xgame::FEvent& E);
	TUniquePtr<Xgame::FMatch> Match;
	Xgame::FSnapshot Last, Next;
	TArray<double> ShotsAt;
	/** from -Keys: when, and what is held from then on */
	TArray<TPair<double, TArray<FKey>>> Script;
	TArray<FKey> Held;
	double Behind = 0;
	uint32 Seq = 0;
	uint8 Me = 0;
};
