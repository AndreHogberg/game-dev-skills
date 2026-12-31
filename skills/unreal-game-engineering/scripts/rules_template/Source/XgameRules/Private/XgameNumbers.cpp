#include "XgameNumbers.h"

namespace Xgame
{
	FString Change(FNumbers& N, const FString& Text)
	{
		TMap<FString, double*> Names =
		{
			{ TEXT("dash.factor"), &N.DashFactor }, { TEXT("dash.time"), &N.DashTime }, { TEXT("dash.wait"), &N.DashWait }, { TEXT("bump.stun"), &N.Stun }, { TEXT("bump.safe"), &N.Safe },
			{ TEXT("coin.every"), &N.CoinEvery }, { TEXT("coin.max"), &N.CoinsMax },
		};
		for (int32 I = 0; I < int32(EKind::Count); ++I)
		{
			const FString Kind = KindNames[I];
			Names.Add(Kind + TEXT(".speed"), &N.Speed[I]);
			Names.Add(Kind + TEXT(".radius"), &N.Radius[I]);
			Names.Add(Kind + TEXT(".drop"), &N.Drop[I]);
		}
		TArray<FString> Parts;
		Text.ParseIntoArray(Parts, TEXT("+"));
		for (const FString& Part : Parts)
		{
			FString Name, Value;
			double** Number = Part.Split(TEXT("="), &Name, &Value) ? Names.Find(Name) : nullptr;
			if (!Number || !Value.IsNumeric()) { return Part; }
			**Number = FCString::Atod(*Value);
		}
		return FString();
	}
}
