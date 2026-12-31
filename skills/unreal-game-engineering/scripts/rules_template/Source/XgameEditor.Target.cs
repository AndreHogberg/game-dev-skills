using UnrealBuildTool;

public class XgameEditorTarget : TargetRules
{
	public XgameEditorTarget(TargetInfo Target) : base(Target)
	{
		Type = TargetType.Editor;
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.AddRange(new string[] { "XgameRules", "Xgame" });
	}
}
