#include "XgameMatchImpl.h"

namespace Xgame
{
	void BotThink(FMatchImpl& M, FRunner& Me)
	{
		Me.Think -= Step;
		if (Me.Think <= Eps)
		{
			Me.Think = 0.2 + M.BotRng() * 0.2; // about as quick as a person changes their mind; a bot that thinks in every step is nobody you can measure with
			Me.Goal = FVector2D::ZeroVector;
			double Best = 0;
			for (const FVector2D& Coin : M.Coins)
			{
				// near coins, but rather not those somebody else will reach first
				double Worth = 1 / (1 + FVector2D::Distance(Me.Pos, Coin));
				for (const FRunner& R : M.Runners) { if (&R != &Me && FVector2D::Distance(R.Pos, Coin) < FVector2D::Distance(Me.Pos, Coin)) { Worth *= 0.7; } }
				if (Worth > Best) { Best = Worth; Me.Goal = Coin; }
			}
			for (const FRunner& R : M.Runners)
			{
				const double Reach = M.N.Speed[int32(Me.Kind)] * M.N.DashFactor * M.N.DashTime;
				if (&R == &Me || Me.DashIn > Eps || R.Coins < 2 || R.Safe > Eps || FVector2D::Distance(R.Pos, Me.Pos) > Reach || M.BotRng() > 0.6) { continue; }
				M.Command(Me.Seat, { ECmd::Dash, FVector2f(R.Pos - Me.Pos) });
				break;
			}
		}
		const FVector2D Way = Me.Goal - Me.Pos;
		M.Input(Me.Seat, { 0, FVector2f(Way.Size() > 0.1 ? Way.GetSafeNormal() : FVector2D::ZeroVector) });
	}
}
