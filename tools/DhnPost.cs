using System.Numerics;
using Meitou.Content;
using Meitou.Data;
using Meitou.Data.Fcs;
using Meitou.Data.Gameplay.Construction;
using Meitou.Data.Ogre;
using Meitou.Data.Physics;
using Meitou.Data.World;

static class DhnPost
{
    const string Folder = "./mods/DorulakExpansion/Buildings/";
    public const string Id = "22-DorulakExpansion.mod";
    const string Material = "23-DorulakExpansion.mod", Base = "24-DorulakExpansion.mod",
        Shell = "25-DorulakExpansion.mod", Inside = "26-DorulakExpansion.mod";
    const string Shack = "4092-TwoStorey.mod";
    public static bool IsNativeCollision(GameDatabase db, string path) =>
        path == Collision(db, Shell);
    static string Collision(GameDatabase db, string id) =>
        id == Base ? Folder + "DHN_Post_Base.xml" : db.Find("4097-TwoStorey.mod")!.GetPath("xml collision");

    public static void Add(FcsFile file, GameDatabase db)
    {
        var shack = db.Find(Shack)!;
        var post = new FcsRecord
        {
            RecordType = FcsRecordType.Building, StringId = Id, Name = "DHN Field Post", Flags = 0x12,
            Strings = { ["building category"] = "BUILDINGS", ["building group"] = "",
                ["Description"] = "A single-room field shelter with a stone plinth, steel frame and sealed observation windows." }
        };
        // Keep the placement, material sounds and door mechanics of the native footprint.
        foreach (var (key,value) in shack.Bools) post.Bools[key] = value;
        foreach (var (key,value) in shack.Ints) post.Ints[key] = value;
        foreach (var (key,value) in shack.Floats) post.Floats[key] = value;
        post.Ints["interior ambience"] = 1;
        post.Floats["building height"] = 66;
        post.Floats["vertical position tolerance"] = 48;
        post.Floats["max slope"] = 18;
        foreach (string key in new[] { "doors", "interior mask" })
            post.References[key] = [new(shack.GetReferences(key).Single().TargetStringId, 0, 0, 0)];
        post.References["shares interiors with"] = [new(Shack, 0, 0, 0)];
        post.References["parts"] = [new(Base, 0, 100, 0), new(Shell, 0, 100, 0)];
        post.References["interior"] = [new(Inside, 0, 0, 0)];
        file.Records.Add(post);
        file.Records.Add(new FcsRecord
        {
            StringId = Material, RecordType = FcsRecordType.MaterialSpec, Name = "DHN post - weathered steel and stone", Flags = 0x12,
            Ints = { ["material type"] = 0 },
            Floats = { ["tile X"] = 1, ["tile Y"] = 1, ["specular mult"] = .32f },
            Filenames = { ["texture map"] = Folder + "DHN_Post.dds" }
        });
        foreach (var (id,name) in new[] { (Base,"Base"), (Shell,"Shell"), (Inside,"Interior") })
        {
            var part = new FcsRecord
            {
                StringId = id, RecordType = FcsRecordType.BuildingPart, Flags = 0x12, Name = "DHN post - " + name,
                Ints = { ["material match chance"] = 100, ["building floor"] = id == Shell ? 1 : 0 },
                Floats = { ["density"] = 1 },
                Bools = { ["above ground"] = id != Inside, ["affects footprint"] = id == Shell, ["is unwalkable roof"] = id == Shell },
                Filenames = { ["phs or mesh"] = Folder + "DHN_Post_" + name + ".mesh" },
                References = { ["material"] = [new(Material, 0, 0, 0)] }
            };
            if (id != Inside) part.Filenames["xml collision"] = Collision(db, id);
            file.Records.Add(part);
        }
    }

    public static void Verify(GameDatabase db, GameInstall game, BuildingLayouts layouts)
    {
        var post = db.Find(Id)!;
        var build = BuildingBuildData.LoadAll(db).Single(b => b.Id == Id);
        var col = new InteriorCollisions(game);
        var room = InteriorVolume.For(db, post, "test", Vector3.Zero, Quaternion.Identity, col);
        var ground = BuildingShape.GroundTriangles(db, post, "test", Vector3.Zero, Quaternion.Identity, false, col);
        if (build.Category != "BUILDINGS" || !build.HasInterior || room == null || !room.Contains(new(-2, 11, -40))
            || room.Contains(new(0, 11, 50)) || room.MaskMeshes.Count != 1 || room.FloorAt(new(0,6,-40)) != 0
            || layouts.Find(post, "Robotics Shop", false) == null || layouts.Find(post, "Mechanical Sign") == null
            || post.GetReferences("doors").Single().TargetStringId != "4093-TwoStorey.mod")
            throw new InvalidDataException("DHN editor, door, interior or layout check failed");
        // Check the walkable floor along the length of the room and the slope beyond the doorway.
        for (int z = -95; z <= 151; z++)
        {
            var expected = z < 23 ? 4.7f : 4.56f - .44636f*(z-21.6f);
            if (BuildingShape.TopOf(ground, new(-16,z)) is not { } hit || Math.Abs(hit.Y - expected) > .35f)
                throw new InvalidDataException($"DHN floor mismatch at {z}");
        }
        var placed = WorldObjectLayout.Building(db, post, "test", new(100,0,100),
            Quaternion.Identity, new BuildingState { WithInterior = true });
        if (!placed.Any(p => p.DoorIndex >= 0 && col.Mesh(p.CollisionPath(false)) != null)
            || !placed.Any(p => p.Source.StringId == Inside && p.Interior && p.Floor == 0)
            || !placed.Any(p => p.Source.StringId == Shell && p.Floor == 1)
            || !placed.Any(p => p.Source.StringId == Base && p.Floor == 0)
            || placed.Count(p => p.Material?.StringId == Material) != 3
            || !File.Exists(CollisionPaths.Resolve(game, db.Find(Material)!.GetPath("texture map"))))
            throw new InvalidDataException("DHN placed mesh, door or material mismatch: " +
                string.Join(", ", placed.Select(p => $"{p.Source.Name} / {p.Material?.Name} / floor {p.Floor} / door {p.DoorIndex}")));
        foreach (var id in new[]{Base,Shell,Inside})
        {
            var part = db.Find(id)!;
            string path = CollisionPaths.Resolve(game, part.GetPath("phs or mesh"))!;
            var mesh = OgreMeshReader.ReadFile(path);
            if (!mesh.TriangleCorners().Any() || mesh.SubMeshes.Count != 1 ||
                (id != Inside && col.Mesh(part.GetPath("xml collision")) == null))
                throw new InvalidDataException($"Missing DHN geometry {id}");
        }
        Console.WriteLine("DHN Field Post: editor record, door, floor, ramp, geometry, interior and layouts verified.");
    }
}
