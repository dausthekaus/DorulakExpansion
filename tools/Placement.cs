using Meitou.Data;
using Meitou.Data.Fcs;
using Meitou.Data.World;

// Meitou can export buildings, but its town placement button isn't implemented in 0.57.
// Stage only an isolated editor export. No edits to the original zone or a game save.
static class Placement
{

    public static TownBuilding Verify(string? source, string stage, GameDatabase db, BuildingLayouts layouts, string townId)
    {
        string Instance = (townId == Expansion.Labs ? "2" : "1") + "-DorulakExpansion-INGAME";
        string State = Instance + "-S5e";
        Directory.CreateDirectory(stage);
        source ??= TestHouse(stage);
        if (!ZoneCoordinate.TryParseFileName(source, out var zone) || !zone.IsInsideGrid)
            throw new InvalidDataException("Expected a zone.X.Y.zone file.");
        var zoneData = FcsReader.ReadFile(source);
        var list = zoneData.Records.SingleOrDefault(r => r.StringId == WorldLevelData.BuildingListId);
        if (zoneData.Records.Count != 2 || list?.Instances.Count != 1 ||
            list.Instances[0].Target != Expansion.StormHouse || list.Instances[0].States.Count != 1)
            throw new InvalidDataException("Use a clean editor export containing just one new Storm House.");
        var house = list.Instances[0];
        var state = zoneData.Records.Single(r => r.StringId == house.States[0]);
        if (state.RecordType != FcsRecordType.GamestateBuilding || state.Bools.GetValueOrDefault("destroyed") ||
            !state.Floats.TryGetValue("world Y pos", out float y) || !float.IsFinite(y) ||
            WorldLayout.ZoneOf(house.Position.X, house.Position.Z) != zone)
            throw new InvalidDataException("Invalid Storm House position or state.");

        // Copy the original bytes to keep Meitou's zone trailer intact.
        var copy = Path.Combine(stage, zone.FileName);
        if (source != copy) File.Copy(source, copy);
        var level = new FcsFile { FileType = FcsFileType.V15, NextId = 3 };
        level.Records.Add(new FcsRecord
        {
            StringId = State, Name = "0", RecordType = FcsRecordType.GamestateTown,
            Strings = { ["instance"] = Instance },
            Ints = { ["zones_count"] = 1, ["zone_x_0"] = zone.X, ["zone_y_0"] = zone.Y }
        });
        level.Records.Add(new FcsRecord
        {
            StringId = "0-townlist", Name = "0", RecordType = FcsRecordType.GamestateTownInstanceList,
            Instances = { new FcsInstance { Id = Instance, Target = townId, States = { State },
                Position = new(house.Position.X, y, house.Position.Z), Rotation = default } }
        });
        FcsWriter.WriteFile(level, Path.Combine(stage, WorldLevelData.LevelFileName));
        var world = WorldLevelData.Load(stage, Array.Empty<string>());
        if (world.Towns().Single().TownId != townId || world.TownZones()[Instance].Single() != zone)
            throw new InvalidDataException("Town failed to load.");
        var home = TownBuildings.Build(db, world, layouts, (_, _) => 0)[Instance].Single();
        if (!home.CanHouse || home.Destroyed || home.BuildingId != Expansion.StormHouse)
            throw new InvalidDataException("Town needs an intact, habitable Storm House.");
        return home;
    }

    // Exercised on every build inside temporary storage. Never installed or packaged.
    static string TestHouse(string stage)
    {
        var zone = new FcsFile { FileType = FcsFileType.V15, NextId = 3 };
        zone.Records.Add(new FcsRecord
        {
            RecordType = FcsRecordType.GamestateBuilding, StringId = "test-S23", Name = "0",
            Floats = { ["world Y pos"] = 450 }, Bools = { ["is complete"] = true }
        });
        zone.Records.Add(new FcsRecord
        {
            RecordType = FcsRecordType.InstanceCollection, StringId = WorldLevelData.BuildingListId, Name = "0",
            Instances = { new FcsInstance { Id = "test", Target = Expansion.StormHouse,
                Position = new(1000, 0, 1000), States = { "test-S23" } } }
        });
        var file = Path.Combine(stage, "zone.32.32.zone");
        FcsWriter.WriteFile(zone, file);
        return file;
    }
}
