#pragma once
#include "CoreMinimal.h"

namespace Xgame
{
	/** Sums of steps fall a hair short of the round number, so compare times with this. */
	inline constexpr double Eps = 1e-6;

	/**
	 * Mulberry32: small, quick, the same everywhere. The order in which numbers are drawn is part of the behaviour. What has to be the same for everybody,
	 * or should not change when something unrelated draws once more, gets a generator of its own.
	 */
	class FRng
	{
	public:
		explicit FRng(uint32 Seed) : State(Seed) {}
		/** 0 <= x < 1 */
		double operator()()
		{
			State += 0x6d2b79f5u;
			uint32 T = (State ^ (State >> 15)) * (1u | State);
			T = (T + (T ^ (T >> 7)) * (61u | T)) ^ T;
			return double(T ^ (T >> 14)) / 4294967296.0;
		}
		int32 Below(int32 N) { return int32((*this)() * N); }
		/** evenly spread over a disc */
		FVector2D InDisc(double Radius)
		{
			// not two arguments of one call: C++ does not promise which of them is worked out first
			const double R = Radius * FMath::Sqrt((*this)());
			const double A = (*this)() * UE_DOUBLE_TWO_PI;
			return FVector2D(R * FMath::Cos(A), R * FMath::Sin(A));
		}
		template <typename T> void Shuffle(TArray<T>& Array) { for (int32 I = Array.Num() - 1; I > 0; --I) { Array.Swap(I, Below(I + 1)); } }
	private:
		uint32 State;
	};
}
