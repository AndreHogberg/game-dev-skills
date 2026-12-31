using UnrealBuildTool;

/** Everything that shows, plays and asks. It may read the rules; the rules know nothing of it. */
public class Xgame : ModuleRules
{
	public Xgame(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new string[] { "Core", "CoreUObject", "Engine", "InputCore", "XgameRules" });
	}
}
