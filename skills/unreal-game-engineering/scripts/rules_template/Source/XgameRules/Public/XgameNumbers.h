#pragma once
#include "CoreMinimal.h"

/**
 * Every number somebody may want to tune, in one place. The rules, the texts of the interface and the measuring tests read it from here,
 * so that a text can never promise something else than the game does.
 */
namespace Xgame
{
	enum class EKind : uint8 { Quick, Heavy, Count };
	inline constexpr const TCHAR* KindNames[] = { TEXT("quick"), TEXT("heavy") };

	/** Found with Xgame.Rules.Balance: with speed 6 and radius 0.7 the heavy ones won 29 % of their matches and the quick ones 5 %; now both win 17 (six seats). */
	/** double, not float: 0.7f is 0.69999998, and a timer made of it ends a step early or late. */
	struct FNumbers
	{
		double Speed[int32(EKind::Count)] = { 7, 5.2 };
		double Radius[int32(EKind::Count)] = { 0.45, 0.6 };
		/** coins that fall out of somebody who is bumped by this kind */
		double Drop[int32(EKind::Count)] = { 2, 4 };
		double DashFactor = 2.6, DashTime = 0.25, DashWait = 3, Stun = 0.5, /** after a bump nobody can bump you again for so long */ Safe = 1;
		double CoinEvery = 0.7, CoinsMax = 16;
	};
	/** Changes numbers by name: "heavy.speed=5.4+dash.wait=2.5". Returns what it could not read, or an empty text. */
	XGAMERULES_API FString Change(FNumbers& N, const FString& Text);
}
