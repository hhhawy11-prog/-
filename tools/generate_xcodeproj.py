"""Generate the checked-in MonoCalendar Xcode project and shared scheme.

Xcode project files are notoriously tedious to edit by hand.  This small
generator keeps every file reference, build file and UUID consistent; rerun it
after adding a Swift file or resource.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECT_DIR = ROOT / "MonoCalendar.xcodeproj"
PROJECT_NAME = "MonoCalendar"
TEST_TARGET_NAME = "MonoCalendarTests"
BUNDLE_ID = "com.example.monocalendar"

APP_SOURCES = [
    "MonoCalendar/App/MonoCalendarApp.swift",
    "MonoCalendar/App/CalendarScreen.swift",
    "MonoCalendar/Models/DayKey.swift",
    "MonoCalendar/Models/Holiday.swift",
    "MonoCalendar/Services/CalendarMath.swift",
    "MonoCalendar/Services/LunarDate.swift",
    "MonoCalendar/Services/HolidayEngine.swift",
    "MonoCalendar/Views/Theme.swift",
    "MonoCalendar/Views/DayCell.swift",
    "MonoCalendar/Views/SelectedDayCard.swift",
    "MonoCalendar/Views/MonthHolidayList.swift",
    "MonoCalendar/Views/SettingsSheet.swift",
]

TEST_SOURCES = [
    "MonoCalendar/Models/DayKey.swift",
    "MonoCalendar/Models/Holiday.swift",
    "MonoCalendar/Services/CalendarMath.swift",
    "MonoCalendar/Services/LunarDate.swift",
    "MonoCalendar/Services/HolidayEngine.swift",
    "MonoCalendarTests/HolidayEngineTests.swift",
]

APP_RESOURCES = [
    "MonoCalendar/Resources/holidays.json",
    "MonoCalendar/Resources/solar_terms.json",
    "MonoCalendar/Resources/Assets.xcassets",
]

TEST_RESOURCES = [
    "MonoCalendar/Resources/holidays.json",
    "MonoCalendar/Resources/solar_terms.json",
]

APP_TARGET_ID = "A10000000000000000000001"
TEST_TARGET_ID = "A10000000000000000000002"
PROJECT_ID = "A10000000000000000000003"


def uid(key: str) -> str:
    return hashlib.md5(key.encode("utf-8")).hexdigest()[:24].upper()


def file_id(rel: str) -> str:
    return uid("file:" + rel)


def build_id(target: str, rel: str) -> str:
    return uid("build:" + target + ":" + rel)


def quote(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def setting_value(value: object) -> str:
    if isinstance(value, bool):
        return "YES" if value else "NO"
    if isinstance(value, int):
        return str(value)
    return quote(str(value))


def settings_block(settings: dict[str, object], indent: str = "\t\t\t") -> list[str]:
    lines = [indent + "buildSettings = {"]
    for key in sorted(settings):
        value = settings[key]
        if isinstance(value, list):
            lines.append(f"{indent}\t{key} = (")
            for item in value:
                lines.append(f"{indent}\t\t{quote(str(item))},")
            lines.append(f"{indent}\t);")
        else:
            lines.append(f"{indent}\t{key} = {setting_value(value)};")
    lines.append(indent + "};")
    return lines


def build_file_lines() -> list[str]:
    entries: list[tuple[str, str, str]] = []
    for rel in APP_SOURCES:
        entries.append((build_id("app", rel), file_id(rel), Path(rel).name + " in Sources"))
    for rel in APP_RESOURCES:
        entries.append((build_id("app", rel), file_id(rel), Path(rel).name + " in Resources"))
    for rel in TEST_SOURCES:
        entries.append((build_id("tests", rel), file_id(rel), Path(rel).name + " in Sources"))
    for rel in TEST_RESOURCES:
        entries.append((build_id("tests", rel), file_id(rel), Path(rel).name + " in Resources"))
    lines = ["/* Begin PBXBuildFile section */"]
    for build, ref, comment in entries:
        lines.append(f"\t\t{build} /* {comment} */ = {{isa = PBXBuildFile; fileRef = {ref}; }};")
    lines.append("/* End PBXBuildFile section */")
    return lines


def file_type(rel: str) -> str:
    if rel.endswith(".swift"):
        return "sourcecode.swift"
    if rel.endswith(".json"):
        return "text.json"
    if rel.endswith(".xcassets"):
        return "folder.assetcatalog"
    return "text"


def file_reference_lines() -> list[str]:
    all_files = sorted(set(APP_SOURCES + APP_RESOURCES + TEST_SOURCES))
    lines = ["/* Begin PBXFileReference section */"]
    for rel in all_files:
        name = Path(rel).name
        lines.append(
            f"\t\t{file_id(rel)} /* {name} */ = {{isa = PBXFileReference; "
            f"lastKnownFileType = {file_type(rel)}; path = {quote(name)}; sourceTree = \"<group>\"; }};"
        )
    lines.append(
        f"\t\t{uid('product:app')} /* {PROJECT_NAME}.app */ = {{isa = PBXFileReference; "
        f"explicitFileType = wrapper.application; includeInIndex = 0; path = {PROJECT_NAME}.app; "
        f"sourceTree = BUILT_PRODUCTS_DIR; }};"
    )
    lines.append(
        f"\t\t{uid('product:tests')} /* {TEST_TARGET_NAME}.xctest */ = {{isa = PBXFileReference; "
        f"explicitFileType = wrapper.cfbundle; includeInIndex = 0; path = {TEST_TARGET_NAME}.xctest; "
        f"sourceTree = BUILT_PRODUCTS_DIR; }};"
    )
    lines.append("/* End PBXFileReference section */")
    return lines


def group_lines() -> list[str]:
    def gid(name: str) -> str:
        return uid("group:" + name)

    lines = ["/* Begin PBXGroup section */"]
    lines += [
        f"\t\t{gid('main')} = {{",
        "\t\t\tisa = PBXGroup;",
        "\t\t\tchildren = (",
        f"\t\t\t\t{gid('MonoCalendar')} /* MonoCalendar */,",
        f"\t\t\t\t{gid('MonoCalendarTests')} /* MonoCalendarTests */,",
        f"\t\t\t\t{gid('Products')} /* Products */,",
        "\t\t\t);",
        "\t\t\tsourceTree = \"<group>\";",
        "\t\t};",
    ]

    def add_group(name: str, path: str | None, children: list[tuple[str, str]]) -> None:
        lines.append(f"\t\t{gid(name)} /* {name} */ = {{")
        lines.append("\t\t\tisa = PBXGroup;")
        lines.append("\t\t\tchildren = (")
        for child_id, comment in children:
            lines.append(f"\t\t\t\t{child_id} /* {comment} */,")
        lines.append("\t\t\t);")
        if path is not None:
            lines.append(f"\t\t\tpath = {quote(path)};")
        lines.append("\t\t\tsourceTree = \"<group>\";")
        lines.append("\t\t};")

    add_group("Products", "Products", [
        (uid("product:app"), f"{PROJECT_NAME}.app"),
        (uid("product:tests"), f"{TEST_TARGET_NAME}.xctest"),
    ])

    for group_name in ["App", "Models", "Services", "Views", "Resources"]:
        rel_dir = f"MonoCalendar/{group_name}"
        children = []
        for rel in sorted(APP_SOURCES + APP_RESOURCES):
            if rel.startswith(rel_dir + "/") and "/" not in rel[len(rel_dir) + 1:]:
                children.append((file_id(rel), Path(rel).name))
        add_group(group_name, group_name, children)

    add_group("MonoCalendar", "MonoCalendar", [
        (gid("App"), "App"),
        (gid("Models"), "Models"),
        (gid("Services"), "Services"),
        (gid("Views"), "Views"),
        (gid("Resources"), "Resources"),
    ])
    add_group("MonoCalendarTests", "MonoCalendarTests", [
        (file_id("MonoCalendarTests/HolidayEngineTests.swift"), "HolidayEngineTests.swift"),
    ])
    lines.append("/* End PBXGroup section */")
    return lines


def build_phase_lines() -> list[str]:
    def phase_id(kind: str, target: str) -> str:
        return uid(f"phase:{kind}:{target}")

    lines: list[str] = []
    for target, source_list, resource_list in [
        ("app", APP_SOURCES, APP_RESOURCES),
        ("tests", TEST_SOURCES, TEST_RESOURCES),
    ]:
        label = "MonoCalendar" if target == "app" else TEST_TARGET_NAME
        lines += ["/* Begin PBXFrameworksBuildPhase section */",
                  f"\t\t{phase_id('frameworks', target)} /* Frameworks */ = {{",
                  "\t\t\tisa = PBXFrameworksBuildPhase;",
                  "\t\t\tbuildActionMask = 2147483647;",
                  "\t\t\tfiles = (",
                  "\t\t\t);",
                  "\t\t\trunOnlyForDeploymentPostprocessing = 0;",
                  "\t\t};",
                  "/* End PBXFrameworksBuildPhase section */"]
        lines += ["/* Begin PBXResourcesBuildPhase section */",
                  f"\t\t{phase_id('resources', target)} /* Resources */ = {{",
                  "\t\t\tisa = PBXResourcesBuildPhase;",
                  "\t\t\tbuildActionMask = 2147483647;",
                  "\t\t\tfiles = ("]
        for rel in resource_list:
            lines.append(f"\t\t\t\t{build_id(target, rel)} /* {Path(rel).name} in Resources */,")
        lines += ["\t\t\t);",
                  "\t\t\trunOnlyForDeploymentPostprocessing = 0;",
                  "\t\t};",
                  "/* End PBXResourcesBuildPhase section */"]
        lines += ["/* Begin PBXSourcesBuildPhase section */",
                  f"\t\t{phase_id('sources', target)} /* Sources */ = {{",
                  "\t\t\tisa = PBXSourcesBuildPhase;",
                  "\t\t\tbuildActionMask = 2147483647;",
                  "\t\t\tfiles = ("]
        for rel in source_list:
            lines.append(f"\t\t\t\t{build_id(target, rel)} /* {Path(rel).name} in Sources */,")
        lines += ["\t\t\t);",
                  "\t\t\trunOnlyForDeploymentPostprocessing = 0;",
                  "\t\t};",
                  "/* End PBXSourcesBuildPhase section */"]
        _ = label
    return lines


def native_target_lines() -> list[str]:
    lines = ["/* Begin PBXNativeTarget section */"]
    for target_id, name, product_type, product_id, config_list, phase_target in [
        (
            APP_TARGET_ID,
            PROJECT_NAME,
            "com.apple.product-type.application",
            uid("product:app"),
            uid("configlist:app"),
            "app",
        ),
        (
            TEST_TARGET_ID,
            TEST_TARGET_NAME,
            "com.apple.product-type.bundle.unit-test",
            uid("product:tests"),
            uid("configlist:tests"),
            "tests",
        ),
    ]:
        lines += [
            f"\t\t{target_id} /* {name} */ = {{",
            "\t\t\tisa = PBXNativeTarget;",
            f"\t\t\tbuildConfigurationList = {config_list} /* Build configuration list for PBXNativeTarget \"{name}\" */;",
            "\t\t\tbuildPhases = (",
            f"\t\t\t\t{uid('phase:sources:' + phase_target)} /* Sources */,",
            f"\t\t\t\t{uid('phase:frameworks:' + phase_target)} /* Frameworks */,",
            f"\t\t\t\t{uid('phase:resources:' + phase_target)} /* Resources */,",
            "\t\t\t);",
            "\t\t\tbuildRules = (",
            "\t\t\t);",
            "\t\t\tdependencies = (",
            "\t\t\t);",
            f"\t\t\tname = {quote(name)};",
            f"\t\t\tproductName = {quote(name)};",
            f"\t\t\tproductReference = {product_id} /* {name}{'.app' if phase_target == 'app' else '.xctest'} */;",
            f"\t\t\tproductType = {quote(product_type)};",
            "\t\t};",
        ]
    lines.append("/* End PBXNativeTarget section */")
    return lines


def project_lines() -> list[str]:
    return [
        "/* Begin PBXProject section */",
        f"\t\t{PROJECT_ID} /* Project object */ = {{",
        "\t\t\tisa = PBXProject;",
        "\t\t\tattributes = {",
        "\t\t\t\tBuildIndependentTargetsInParallel = 1;",
        "\t\t\t\tLastSwiftUpdateCheck = 1600;",
        "\t\t\t\tLastUpgradeCheck = 1600;",
        "\t\t\t\tTargetAttributes = {",
        f"\t\t\t\t\t{APP_TARGET_ID} = {{",
        "\t\t\t\t\t\tCreatedOnToolsVersion = 16.0;",
        "\t\t\t\t\t};",
        f"\t\t\t\t\t{TEST_TARGET_ID} = {{",
        "\t\t\t\t\t\tCreatedOnToolsVersion = 16.0;",
        "\t\t\t\t\t};",
        "\t\t\t\t};",
        "\t\t\t};",
        f"\t\t\tbuildConfigurationList = {uid('configlist:project')} /* Build configuration list for PBXProject \"{PROJECT_NAME}\" */;",
        "\t\t\tcompatibilityVersion = \"Xcode 14.0\";",
        "\t\t\tdevelopmentRegion = \"zh-Hans\";",
        "\t\t\thasScannedForEncodings = 0;",
        "\t\t\tknownRegions = (",
        "\t\t\t\ten,",
        "\t\t\t\tBase,",
        "\t\t\t\t\"zh-Hans\",",
        "\t\t\t);",
        f"\t\t\tmainGroup = {uid('group:main')};",
        f"\t\t\tproductRefGroup = {uid('group:Products')} /* Products */;",
        "\t\t\tprojectDirPath = \"\";",
        "\t\t\tprojectRoot = \"\";",
        "\t\t\ttargets = (",
        f"\t\t\t\t{APP_TARGET_ID} /* {PROJECT_NAME} */,",
        f"\t\t\t\t{TEST_TARGET_ID} /* {TEST_TARGET_NAME} */,",
        "\t\t\t);",
        "\t\t};",
        "/* End PBXProject section */",
    ]


def project_settings(debug: bool) -> dict[str, object]:
    settings: dict[str, object] = {
        "ALWAYS_SEARCH_USER_PATHS": False,
        "CLANG_CXX_LANGUAGE_STANDARD": "gnu++20",
        "CLANG_ENABLE_MODULES": True,
        "CLANG_ENABLE_OBJC_ARC": True,
        "CLANG_ENABLE_OBJC_WEAK": True,
        "COPY_PHASE_STRIP": False,
        "ENABLE_USER_SCRIPT_SANDBOXING": True,
        "GCC_C_LANGUAGE_STANDARD": "gnu17",
        "GCC_NO_COMMON_BLOCKS": True,
        "IPHONEOS_DEPLOYMENT_TARGET": "16.0",
        "SDKROOT": "iphoneos",
        "SWIFT_VERSION": "5.0",
    }
    if debug:
        settings.update(
            {
                "DEBUG_INFORMATION_FORMAT": "dwarf",
                "ENABLE_TESTABILITY": True,
                "GCC_OPTIMIZATION_LEVEL": "0",
                "GCC_PREPROCESSOR_DEFINITIONS": ["DEBUG=1", "$(inherited)"],
                "ONLY_ACTIVE_ARCH": True,
                "SWIFT_ACTIVE_COMPILATION_CONDITIONS": "DEBUG $(inherited)",
                "SWIFT_OPTIMIZATION_LEVEL": "-Onone",
            }
        )
    else:
        settings.update(
            {
                "DEBUG_INFORMATION_FORMAT": "dwarf-with-dsym",
                "ENABLE_NS_ASSERTIONS": False,
                "SWIFT_COMPILATION_MODE": "wholemodule",
                "SWIFT_OPTIMIZATION_LEVEL": "-O",
                "VALIDATE_PRODUCT": True,
            }
        )
    return settings


def app_settings(debug: bool) -> dict[str, object]:
    settings: dict[str, object] = {
        "ASSETCATALOG_COMPILER_APPICON_NAME": "AppIcon",
        "ASSETCATALOG_COMPILER_GLOBAL_ACCENT_COLOR_NAME": "AccentColor",
        "CODE_SIGN_STYLE": "Automatic",
        "CURRENT_PROJECT_VERSION": "1",
        "ENABLE_PREVIEWS": True,
        "GENERATE_INFOPLIST_FILE": True,
        "INFOPLIST_KEY_CFBundleDisplayName": "墨历",
        "INFOPLIST_KEY_LSApplicationCategoryType": "public.app-category.productivity",
        "INFOPLIST_KEY_UIApplicationSceneManifest_Generation": True,
        "INFOPLIST_KEY_UIApplicationSupportsIndirectInputEvents": True,
        "INFOPLIST_KEY_UILaunchScreen_Generation": True,
        "INFOPLIST_KEY_UISupportedInterfaceOrientations": "UIInterfaceOrientationPortrait",
        "IPHONEOS_DEPLOYMENT_TARGET": "16.0",
        "LD_RUNPATH_SEARCH_PATHS": "$(inherited) @executable_path/Frameworks",
        "MARKETING_VERSION": "1.0.0",
        "PRODUCT_BUNDLE_IDENTIFIER": BUNDLE_ID,
        "PRODUCT_NAME": "$(TARGET_NAME)",
        "SWIFT_EMIT_LOC_STRINGS": True,
        "SWIFT_VERSION": "5.0",
        "TARGETED_DEVICE_FAMILY": "1",
    }
    return settings


def test_settings(debug: bool) -> dict[str, object]:
    return {
        "CODE_SIGN_STYLE": "Automatic",
        "CURRENT_PROJECT_VERSION": "1",
        "GENERATE_INFOPLIST_FILE": True,
        "IPHONEOS_DEPLOYMENT_TARGET": "16.0",
        "LD_RUNPATH_SEARCH_PATHS": "$(inherited) @executable_path/Frameworks @loader_path/Frameworks",
        "MARKETING_VERSION": "1.0",
        "PRODUCT_BUNDLE_IDENTIFIER": BUNDLE_ID + ".tests",
        "PRODUCT_NAME": "$(TARGET_NAME)",
        "SWIFT_VERSION": "5.0",
        "TARGETED_DEVICE_FAMILY": "1",
    }


def configuration_lines() -> list[str]:
    lines = ["/* Begin XCBuildConfiguration section */"]
    specs = [
        ("project", "Debug", project_settings(True)),
        ("project", "Release", project_settings(False)),
        ("app", "Debug", app_settings(True)),
        ("app", "Release", app_settings(False)),
        ("tests", "Debug", test_settings(True)),
        ("tests", "Release", test_settings(False)),
    ]
    for owner, name, settings in specs:
        lines.append(f"\t\t{uid('config:' + owner + ':' + name)} /* {name} */ = {{")
        lines.append("\t\t\tisa = XCBuildConfiguration;")
        lines += settings_block(settings, indent="\t\t\t")
        lines.append(f"\t\t\tname = {name};")
        lines.append("\t\t};")
    lines.append("/* End XCBuildConfiguration section */")
    return lines


def configuration_list_lines() -> list[str]:
    lines = ["/* Begin XCConfigurationList section */"]
    for owner, label in [
        ("project", f'Build configuration list for PBXProject "{PROJECT_NAME}"'),
        ("app", f'Build configuration list for PBXNativeTarget "{PROJECT_NAME}"'),
        ("tests", f'Build configuration list for PBXNativeTarget "{TEST_TARGET_NAME}"'),
    ]:
        lines += [
            f"\t\t{uid('configlist:' + owner)} /* {label} */ = {{",
            "\t\t\tisa = XCConfigurationList;",
            "\t\t\tbuildConfigurations = (",
            f"\t\t\t\t{uid('config:' + owner + ':Debug')} /* Debug */,",
            f"\t\t\t\t{uid('config:' + owner + ':Release')} /* Release */,",
            "\t\t\t);",
            "\t\t\tdefaultConfigurationIsVisible = 0;",
            "\t\t\tdefaultConfigurationName = Release;",
            "\t\t};",
        ]
    lines.append("/* End XCConfigurationList section */")
    return lines


def pbxproj() -> str:
    lines = [
        "// !$*UTF8*$!",
        "{",
        "\tarchiveVersion = 1;",
        "\tclasses = {",
        "\t};",
        "\tobjectVersion = 56;",
        "\tobjects = {",
        "",
    ]
    for section in [
        build_file_lines(),
        file_reference_lines(),
        group_lines(),
        build_phase_lines(),
        native_target_lines(),
        project_lines(),
        configuration_lines(),
        configuration_list_lines(),
    ]:
        lines.extend(section)
        lines.append("")
    lines += [
        "\t};",
        f"\trootObject = {PROJECT_ID} /* Project object */;",
        "}",
        "",
    ]
    return "\n".join(lines)


def scheme() -> str:
    app_ref = f'''<BuildableReference
               BuildableIdentifier = "primary"
               BlueprintIdentifier = "{APP_TARGET_ID}"
               BuildableName = "{PROJECT_NAME}.app"
               BlueprintName = "{PROJECT_NAME}"
               ReferencedContainer = "container:{PROJECT_NAME}.xcodeproj">
            </BuildableReference>'''
    test_ref = f'''<BuildableReference
               BuildableIdentifier = "primary"
               BlueprintIdentifier = "{TEST_TARGET_ID}"
               BuildableName = "{TEST_TARGET_NAME}.xctest"
               BlueprintName = "{TEST_TARGET_NAME}"
               ReferencedContainer = "container:{PROJECT_NAME}.xcodeproj">
            </BuildableReference>'''
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<Scheme
   LastUpgradeVersion = "1600"
   version = "1.7">
   <BuildAction
      parallelizeBuildables = "YES"
      buildImplicitDependencies = "YES">
      <BuildActionEntries>
         <BuildActionEntry
            buildForTesting = "YES"
            buildForRunning = "YES"
            buildForProfiling = "YES"
            buildForArchiving = "YES"
            buildForAnalyzing = "YES">
            {app_ref}
         </BuildActionEntry>
         <BuildActionEntry
            buildForTesting = "YES"
            buildForRunning = "NO"
            buildForProfiling = "NO"
            buildForArchiving = "NO"
            buildForAnalyzing = "NO">
            {test_ref}
         </BuildActionEntry>
      </BuildActionEntries>
   </BuildAction>
   <TestAction
      buildConfiguration = "Debug"
      selectedDebuggerIdentifier = "Xcode.DebuggerFoundation.Debugger.LLDB"
      selectedLauncherIdentifier = "Xcode.DebuggerFoundation.Launcher.LLDB"
      shouldUseLaunchSchemeArgsEnv = "YES"
      shouldAutocreateTestPlan = "YES">
      <Testables>
         <TestableReference
            skipped = "NO"
            parallelizable = "YES">
            {test_ref}
         </TestableReference>
      </Testables>
   </TestAction>
   <LaunchAction
      buildConfiguration = "Debug"
      selectedDebuggerIdentifier = "Xcode.DebuggerFoundation.Debugger.LLDB"
      selectedLauncherIdentifier = "Xcode.DebuggerFoundation.Launcher.LLDB"
      launchStyle = "0"
      useCustomWorkingDirectory = "NO"
      ignoresPersistentStateOnLaunch = "NO"
      debugDocumentVersioning = "YES"
      debugServiceExtension = "internal"
      allowLocationSimulation = "YES">
      <BuildableProductRunnable
         runnableDebuggingMode = "0">
         {app_ref}
      </BuildableProductRunnable>
   </LaunchAction>
   <ProfileAction
      buildConfiguration = "Release"
      shouldUseLaunchSchemeArgsEnv = "YES"
      savedToolIdentifier = ""
      useCustomWorkingDirectory = "NO"
      debugDocumentVersioning = "YES">
      <BuildableProductRunnable
         runnableDebuggingMode = "0">
         {app_ref}
      </BuildableProductRunnable>
   </ProfileAction>
   <AnalyzeAction
      buildConfiguration = "Debug">
   </AnalyzeAction>
   <ArchiveAction
      buildConfiguration = "Release"
      revealArchiveInOrganizer = "YES">
   </ArchiveAction>
</Scheme>
'''


def main() -> None:
    missing = [
        rel for rel in APP_SOURCES + TEST_SOURCES + APP_RESOURCES + TEST_RESOURCES
        if not (ROOT / rel).exists()
    ]
    if missing:
        raise FileNotFoundError("Missing project files: " + ", ".join(missing))

    PROJECT_DIR.mkdir(parents=True, exist_ok=True)
    (PROJECT_DIR / "project.pbxproj").write_text(pbxproj(), encoding="utf-8")
    (PROJECT_DIR / "project.xcworkspace").mkdir(exist_ok=True)
    (PROJECT_DIR / "project.xcworkspace" / "contents.xcworkspacedata").write_text(
        "<?xml version=\"1.0\" encoding=\"UTF-8\"?>\n"
        "<Workspace version = \"1.0\">\n"
        "   <FileRef location = \"self:\"></FileRef>\n"
        "</Workspace>\n",
        encoding="utf-8",
    )
    schemes = PROJECT_DIR / "xcshareddata" / "xcschemes"
    schemes.mkdir(parents=True, exist_ok=True)
    (schemes / f"{PROJECT_NAME}.xcscheme").write_text(scheme(), encoding="utf-8")
    print("Wrote", PROJECT_DIR / "project.pbxproj")
    print("Wrote", schemes / f"{PROJECT_NAME}.xcscheme")


if __name__ == "__main__":
    main()
