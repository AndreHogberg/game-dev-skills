using UnrealBuildTool;

/** The whole game as plain C++: numbers, simulation, match flow, bots. No UObjects, no actors, no physics engine, nothing beyond Core. */
public class XgameRules : ModuleRules
{
	public XgameRules(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		// the same results in every build, also with an optimising compiler
		FPSemantics = FPSemanticsMode.Precise;
		PublicDependencyModuleNames.AddRange(new string[] { "Core" });
	}
}
