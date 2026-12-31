using UnrealBuildTool;

public class XgameTarget : TargetRules
{
	public XgameTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Game;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.AddRange(new string[] { "XgameRules", "Xgame" });
	}
}
