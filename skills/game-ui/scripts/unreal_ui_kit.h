// The parts of a hand-painted Slate interface that take longest to find out. One header, no other files. Unreal 5.9.
// Modules for Build.cs: Core, CoreUObject, Engine, RenderCore, Slate, SlateCore, and in editor builds nothing more.
//
//   #include "unreal_ui_kit.h"
//   int32 SMyBar::OnPaint(const FPaintArgs&, const FGeometry& G, const FSlateRect&, FSlateWindowElementList& Out, int32 L, const FWidgetStyle& St, bool) const
//   {
//       UiKit::FPainter P(G, Out, L, St);                    // all measures in design units, origin = left upper corner of the widget
//       P.Box(&Frame, 0, 0, 378, 34); P.Text(TEXT("1,240"), Font, 189, 17, FLinearColor::White, 0.5f, 2); return L + 4;
//   }
//
// The brushes must outlive the frame: Slate keeps pointers to them. Keep them in a cache and empty it before the engine goes down.
#pragma once
#include "CoreMinimal.h"
#include "Async/Async.h"
#include "Engine/GameViewportClient.h"
#include "Engine/Texture2D.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "ImageUtils.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/FileHelper.h"
#include "Rendering/DrawElements.h"
#include "Rendering/SlateRenderer.h"
#include "UnrealClient.h"
#include "UObject/StrongObjectPtr.h"
#include "Widgets/SCompoundWidget.h"
#include "Widgets/SNullWidget.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#include "ShaderCompiler.h"
#include "TextureCompiler.h"
#endif

namespace UiKit
{
	/** Moves Cur towards To: 63 % of the way in Tau seconds, at any frame rate, and may change its mind at any time. */
	inline float Ease(float Cur, float To, float Dt, float Tau) { const float N = To + (Cur - To) * FMath::Exp(-Dt / FMath::Max(Tau, 1e-3f)); return FMath::Abs(N - To) < 0.0015f ? To : N; }
	inline float OutCubic(float T) { T = 1.f - FMath::Clamp(T, 0.f, 1.f); return 1.f - T * T * T; }
	inline float OutBack(float T) { T = FMath::Clamp(T, 0.f, 1.f) - 1.f; return 1.f + 2.4f * T * T * T + 1.4f * T * T; }

	/** A brush from a texture. Size = the size in design units that the art stands for (about half its pixels). Margin = share of the texture that must not stretch; 0 = plain picture. */
	inline FSlateBrush MakeBrush(UTexture2D* T, FVector2f Size, FMargin Margin = FMargin(0.f), bool bTile = false)
	{
		FSlateBrush B; B.TintColor = FSlateColor(FLinearColor::White); if (!T) { B.DrawAs = ESlateBrushDrawType::NoDrawType; return B; }
#if WITH_EDITOR
		UTexture* Wait = T; FTextureCompilingManager::Get().FinishCompilation(MakeArrayView(&Wait, 1)); // until then the editor hands out a 32 x 32 stand-in, and Slate keeps that size for the corners
#endif
		const bool bNine = Margin.Left + Margin.Right + Margin.Top + Margin.Bottom > 0.f; B.SetResourceObject(T); B.ImageType = ESlateBrushImageType::FullColor; B.ImageSize = Size; B.Margin = Margin; B.DrawAs = bNine ? ESlateBrushDrawType::Box : ESlateBrushDrawType::Image; if (bTile) { B.Tiling = ESlateBrushTileType::Both; }
		return B;
	}

	/** A material as a brush, with parameters that may be set each frame. */
	struct FMaterialBrush
	{
		TStrongObjectPtr<UMaterialInstanceDynamic> M; FSlateBrush B; TMap<FName, float> Last;
		explicit FMaterialBrush(UMaterialInterface* Parent) { if (Parent) { M.Reset(UMaterialInstanceDynamic::Create(Parent, GetTransientPackage())); B.SetResourceObject(M.Get()); B.DrawAs = ESlateBrushDrawType::Image; } else { B.DrawAs = ESlateBrushDrawType::NoDrawType; } B.TintColor = FSlateColor(FLinearColor::White); }
		FMaterialBrush(const FMaterialBrush&) = delete; FMaterialBrush& operator=(const FMaterialBrush&) = delete;
		FMaterialBrush& Set(FName P, float V) { float& L = Last.FindOrAdd(P, MAX_flt); if (M && L != V) { L = V; M->SetScalarParameterValue(P, V); } return *this; }
		FMaterialBrush& Set(FName P, const FLinearColor& V) { if (M) { M->SetVectorParameterValue(P, V); } return *this; }
		FMaterialBrush& Set(FName P, UTexture* V) { if (M && V) { M->SetTextureParameterValue(P, V); } return *this; }
	};

	inline FVector2f Measure(const FString& S, const FSlateFontInfo& F) { return FVector2f(FSlateApplication::Get().GetRenderer()->GetFontMeasureService()->Measure(S, F, 1.f)); }

	struct FPainter
	{
		const FGeometry& G; FSlateWindowElementList& Out; int32 L; FLinearColor Tint;
		FPainter(const FGeometry& InG, FSlateWindowElementList& InOut, int32 InL, const FWidgetStyle& Style) : G(InG), Out(InOut), L(InL), Tint(Style.GetColorAndOpacityTint()) {}

		/** A picture or a nine-slice piece. Slate reads the corners in texture pixels and ignores ImageSize. So the piece is drawn in texture pixels and scaled as a whole; in too small a box its corners shrink instead of being squashed. */
		void Box(const FSlateBrush* B, float X, float Y, float W, float H, FLinearColor C = FLinearColor::White, int32 Up = 0) const
		{
			if (!B || B->DrawAs == ESlateBrushDrawType::NoDrawType || W <= 0.f || H <= 0.f || C.A * Tint.A < 0.003f) { return; }
			if (const UTexture2D* T = B->DrawAs == ESlateBrushDrawType::Box ? Cast<UTexture2D>(B->GetResourceObject()) : nullptr)
			{
				const FVector2f D(B->ImageSize); const FMargin& M = B->Margin; const float K = FMath::Min3(1.f, W / FMath::Max(1.f, D.X * (M.Left + M.Right)), H / FMath::Max(1.f, D.Y * (M.Top + M.Bottom)));
				const FVector2f Z(D.X * K / FMath::Max(1, T->GetSizeX()), D.Y * K / FMath::Max(1, T->GetSizeY()));
				FSlateDrawElement::MakeBox(Out, L + Up, G.ToPaintGeometry(FVector2f(W / Z.X, H / Z.Y), FSlateLayoutTransform(FVector2f(X, Y)), FSlateRenderTransform(FScale2f(Z.X, Z.Y)), FVector2f(0.f, 0.f)), B, ESlateDrawEffect::None, C * Tint); return;
			}
			FSlateDrawElement::MakeBox(Out, L + Up, G.ToPaintGeometry(FVector2f(W, H), FSlateLayoutTransform(FVector2f(X, Y))), B, ESlateDrawEffect::None, C * Tint);
		}

		/** One line. Align 0 = X is the left edge, 0.5 the middle, 1 the right edge; Y is the middle of the line. The outline fades faster than the letters, or a fading text turns into a dark smear. */
		void Text(const FString& S, const FSlateFontInfo& Font, float X, float Y, FLinearColor C, float Align = 0.f, int32 Up = 1, float Scale = 1.f, bool bShadow = true) const
		{
			const float Seen = C.A * Tint.A; if (S.IsEmpty() || Seen < 0.003f) { return; } FSlateFontInfo F = Font; F.OutlineSettings.OutlineColor.A *= FMath::Min(1.f, Seen * Seen);
			const FVector2f M = Measure(S, F), P(X - M.X * Align, Y - M.Y * 0.5f);
			auto At = [&](float Dy) { const FSlateLayoutTransform T(P + FVector2f(0.f, Dy)); return G.ToPaintGeometry(M, T, FSlateRenderTransform(Scale), FVector2f(Align, 0.5f)); };
			if (bShadow) { FSlateFontInfo Sf = F; Sf.OutlineSettings.OutlineColor.A *= 0.5f; FSlateDrawElement::MakeText(Out, L + Up, At(FMath::Max(1.5f, M.Y * 0.06f)), S, Sf, ESlateDrawEffect::None, FLinearColor(0.f, 0.f, 0.f, 0.75f * Seen * Seen)); }
			FSlateDrawElement::MakeText(Out, L + Up + (bShadow ? 1 : 0), At(0.f), S, F, ESlateDrawEffect::None, C * Tint);
		}
	};

	/** A part of the interface that opens and closes. Built when it opens, dropped when it has closed; takes no input while it closes. Call Step each frame. */
	class SLayer : public SCompoundWidget
	{
	public:
		SLATE_BEGIN_ARGS(SLayer) : _On(false), _Slide(FVector2f(0.f, 30.f)), _In(0.22f), _Out(0.13f) {}
			SLATE_ATTRIBUTE(bool, On)
			SLATE_ARGUMENT(TFunction<TSharedRef<SWidget>()>, Build)
			SLATE_ARGUMENT(FVector2f, Slide)
			SLATE_ARGUMENT(float, In)
			SLATE_ARGUMENT(float, Out)
		SLATE_END_ARGS()
		void Construct(const FArguments& Args) { On = Args._On; Build = Args._Build; Slide = Args._Slide; In = Args._In; OutTime = Args._Out; SetVisibility(EVisibility::Collapsed); }
		bool IsOpen() const { return bOpen; }
		/** Seconds since it opened; confirm buttons of a gamepad count only after about 0.45. */
		float Age() const { return Since; }
		void Step(float Dt)
		{
			const bool bWant = On.Get(); if (bWant != bOpen) { bOpen = bWant; if (bOpen) { Since = 0.f; Content = Build ? Build() : SNullWidget::NullWidget; ChildSlot[Content.ToSharedRef()]; } } Since += Dt;
			if (!bOpen && A <= 0.f) { if (Content) { Content.Reset(); ChildSlot[SNullWidget::NullWidget]; SetVisibility(EVisibility::Collapsed); } return; }
			A = FMath::Clamp(A + (bOpen ? Dt / FMath::Max(In, 0.01f) : -Dt / FMath::Max(OutTime, 0.01f)), 0.f, 1.f); const float K = bOpen ? OutCubic(A) : A;
			SetVisibility(bOpen ? EVisibility::SelfHitTestInvisible : EVisibility::HitTestInvisible); SetColorAndOpacity(FLinearColor(1.f, 1.f, 1.f, K)); if (Content) { Content->SetRenderTransform(FSlateRenderTransform(Slide * (1.f - K))); }
		}
	private:
		TAttribute<bool> On; TFunction<TSharedRef<SWidget>()> Build; FVector2f Slide = FVector2f::ZeroVector; float In = 0.22f, OutTime = 0.13f, A = 0.f, Since = 0.f; bool bOpen = false; TSharedPtr<SWidget> Content;
	};

	/** Pictures, shaders or levels are still being prepared: a screenshot now would show stand-ins. Wait until this is false, then a few frames more. */
	inline bool StillLoading()
	{
#if WITH_EDITOR
		if ((GShaderCompilingManager && GShaderCompilingManager->GetNumRemainingJobs() > 0) || FAssetCompilingManager::Get().GetNumRemainingAssets() > 0) { return true; }
#endif
		return IsAsyncLoading();
	}

	/** Saves the next frame with the interface on it as a PNG with full opacity. Done is called on the game thread when the file is written. */
	inline void SaveShot(const FString& File, TFunction<void()> Done)
	{
		TSharedRef<FDelegateHandle> H = MakeShared<FDelegateHandle>();
		*H = UGameViewportClient::OnScreenshotCaptured().AddLambda([File, Done, H](int32 X, int32 Y, const TArray<FColor>& Px)
		{
			TArray<FColor> Copy = Px; for (FColor& Q : Copy) { Q.A = 255; }
			Async(EAsyncExecution::ThreadPool, [X, Y, File, Done, H, Copy = MoveTemp(Copy)]
			{
				TArray64<uint8> Png; FImageUtils::PNGCompressImageArray(X, Y, TArrayView64<const FColor>(Copy.GetData(), Copy.Num()), Png); FFileHelper::SaveArrayToFile(Png, *File);
				AsyncTask(ENamedThreads::GameThread, [Done, H] { UGameViewportClient::OnScreenshotCaptured().Remove(*H); if (Done) { Done(); } }); // not inside the call itself, the list is being walked there
			});
		});
		FScreenshotRequest::RequestScreenshot(File, true, false); // true = with the interface
	}
}
