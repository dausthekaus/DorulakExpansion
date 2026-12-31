using System.Numerics;
using System.Text.Json;
using Meitou.Content;
using Meitou.Data;
using Meitou.Data.Fcs;
using Meitou.Data.Gameplay.Construction;
using Meitou.Data.Ogre;
using Meitou.Data.Physics;
using Meitou.Data.World;

static class Stationhouse
{
    public const string Research = "2995-gamedata.base", Hall = "27-DorulakExpansion.mod",
        Tower = "39-DorulakExpansion.mod", Locker = "34-DorulakExpansion.mod", Table = "36-DorulakExpansion.mod";
    const string Folder = "./mods/DorulakExpansion/Buildings/";
    const string Workshop = "DHN Workshop";
    static string Id(int n) => $"{n}-DorulakExpansion.mod";
    static readonly string[] Unlocks = [DhnPost.Id, Hall, Tower, Locker, Table];

    public static void Add(FcsFile file, GameDatabase db)
    {
        FcsRecord Building(string id, string name, string donor, string description)
        {
            var source = db.Find(donor)!;
            var r = new FcsRecord { RecordType = FcsRecordType.Building, StringId = id, Name = name, Flags = 0x12 };
            foreach (var (key,value) in source.Bools) r.Bools[key] = value;
            foreach (var (key,value) in source.Ints) r.Ints[key] = value;
            foreach (var (key,value) in source.Floats) r.Floats[key] = value;
            r.Strings["building category"] = source.GetString("building category");
            r.Strings["Description"] = description;
            r.Floats["scale"] = 1;
            file.Records.Add(r);
            return r;
        }
        void Part(FcsRecord parent, int n, string name, string list, int floor, bool footprint = false)
        {
            var path = Folder + "DHN_" + name;
            var part = new FcsRecord
            {
                StringId = Id(n), RecordType = FcsRecordType.BuildingPart, Name = "DHN " + name, Flags = 0x12,
                Ints = { ["material match chance"] = 100, ["building floor"] = floor },
                Floats = { ["density"] = 1 },
                Bools = { ["above ground"] = footprint, ["affects footprint"] = footprint,
                    ["is stairs"] = name.EndsWith("_Steps"), ["is unwalkable roof"] = name.EndsWith("_Shell") },
                Filenames = { ["phs or mesh"] = path + ".mesh", ["xml collision"] = path + ".xml" }
            };
            if (name.EndsWith("_Lower")) part.Filenames.Remove("xml collision");
            if (list != "interior mask") part.References["material"] = [new(Id(23),0,0,0)];
            file.Records.Add(part);
            if (!parent.References.ContainsKey(list)) parent.References[list] = [];
            parent.References[list].Add(new(Id(n),0,list == "interior mask" ? 0 : 100,0));
        }

        var hall = Building(Hall, "DHN Stationhouse", "4078-D-TwoStorey.mod",
            "Two floors for a power armor workshop. Keep the long entrance ramp clear. Build the Power Armor Workbench separately downstairs.");
        hall.Floats["vertical position tolerance"] = 62;
        hall.Floats["max slope"] = 18;
        hall.Floats["building height"] = 139;
        hall.Ints["interior ambience"] = 1;
        hall.References["doors"] = [new("4093-TwoStorey.mod",0,0,0)];
        hall.References["construction"] = [new("580-gamedata.base",30,0,0),new("42159-gamedata.base",10,0,0)];
        Part(hall,28,"Hall_Base","parts",0);
        Part(hall,38,"Hall_Lower","parts",1);
        Part(hall,29,"Hall_Shell","parts",2,true);
        Part(hall,30,"Hall_Room","interior",0);
        Part(hall,31,"Hall_Steps","interior",0);
        Part(hall,32,"Hall_Deck","interior",1);
        Part(hall,33,"Hall_Mask","interior mask",0);

        var tower = Building(Tower, "DHN Control Tower", "4078-D-TwoStorey.mod",
            "Two-storey station control room with a sheltered porch and an observation balcony above the entrance.");
        tower.Floats["vertical position tolerance"] = 62;
        tower.Floats["max slope"] = 18;
        tower.Floats["building height"] = 184;
        tower.Ints["interior ambience"] = 1;
        tower.References["doors"] = [new("4093-TwoStorey.mod",0,0,0)];
        tower.References["construction"] = [new("580-gamedata.base",24,0,0),new("42159-gamedata.base",8,0,0)];
        Part(tower,40,"Tower_Base","parts",0);
        Part(tower,41,"Tower_Lower","parts",1);
        Part(tower,42,"Tower_Shell","parts",2,true);
        Part(tower,43,"Tower_Room","interior",0);
        Part(tower,44,"Tower_Steps","interior",0);
        Part(tower,45,"Tower_Deck","interior",1);
        Part(tower,46,"Tower_Mask","interior mask",0);

        var locker = Building(Locker, "DHN Tool Locker", "3466-otto.mod", "A tall steel cabinet for tools, spare parts and supplies.");
        locker.Ints["build materials"] = 2;
        locker.Floats["building height"] = 22;
        locker.References["functionality"] = [new("2950-gamedata.base",0,0,0)];
        locker.References["construction"] = [new("42159-gamedata.base",2,0,0)];
        Part(locker,35,"Locker","parts",0,true);
        var table = Building(Table, "DHN Service Table", "3472-otto.mod", "A steel table with a ribbed top for sorting salvaged parts.");
        table.References["functionality"] = [new("14498-gamedata.base",0,0,0)];
        table.References["construction"] = [new("42159-gamedata.base",1,0,0)];
        Part(table,37,"Table","parts",0,true);

        var research = db.Find(Research)!;
        if (research.Type != FcsRecordType.Research || research.BaseName != "Heavy Building Foundations")
            throw new InvalidDataException("Heavy Building Foundations not found");
        file.Records.Add(new FcsRecord
        {
            RecordType = FcsRecordType.Research, Name = research.BaseName, StringId = Research, Flags = 0x11,
            References = { ["enable buildings"] = Unlocks.Select(id => new FcsReference(id,0,0,0)).ToList() }
        });
    }

    // Native town/editor layout. Player-built rooms stay empty and keep PAF's own research gate.
    public static void Layout(string folder)
    {
        Directory.CreateDirectory(folder);
        var file = new FcsFile { FileType = FcsFileType.V15 };
        // Keep the original workshop (1–31) and watch (32–54) instance IDs across updates.
        int index=55;
        AddLayout(Hall,Workshop,"art/workshop.json");
        AddLayout(Tower,StationResidents.WatchLayout,"art/watch.json");
        void AddLayout(string building,string layout,string source)
        {
            var room = new FcsRecord
            {
                RecordType=FcsRecordType.InstanceCollection, StringId=building+"-"+layout, Name=layout,
                Strings={ ["associated building"]=building }, Bools={ ["is exterior"]=false }
            };
            file.Records.Add(room);
            using var doc = JsonDocument.Parse(File.ReadAllBytes(source));
            foreach (var row in doc.RootElement.EnumerateArray())
            {
                int rowIndex=room.Instances.Count;
                int slot=building==Hall && rowIndex<31 ? 1+rowIndex :
                    building==Tower && rowIndex<23 && rowIndex is not (3 or 17) ? 32+rowIndex : index++;
                var key=$"{slot}-DorulakExpansion-DHN";
                int floor=row[1].GetInt32();
                float y = floor*54 + (row[0].GetString()=="5418-lights_otto.mod" ? 55.9f : 5.1f);
                file.Records.Add(new FcsRecord
                {
                    RecordType=FcsRecordType.GamestateBuilding, StringId=key+"-S23", Name="0",
                    Ints={ ["floornum"]=floor, ["flags"]=0 }, Bools={ ["is complete"]=true },
                    Floats={ ["construction progress"]=1 }
                });
                room.Instances.Add(new FcsInstance
                {
                    Id=key, States={key+"-S23"}, Target=row[0].GetString()!,
                    Position = new(row[2].GetSingle(),y,-row[3].GetSingle()),
                    Rotation = Quaternion.CreateFromAxisAngle(Vector3.UnitY,row[4].GetSingle()*MathF.PI/180)
                });
            }
        }
        file.NextId=index;
        FcsWriter.WriteFile(file,Path.Combine(folder,"interiors.level"));
    }

    public static void Verify(GameDatabase db,GameInstall game,BuildingLayouts layouts)
    {
        var post=db.Find(Hall)!;
        var unlocked=ResearchGate.Unlocked(db,[Research]);
        if (!unlocked.IsSupersetOf(Unlocks) || ResearchGate.Unlocked(db,[ResearchGate.DefaultStartId]).Overlaps(Unlocks)
            || unlocked.Contains("200-PowerArmorFramework.mod")) throw new InvalidDataException("Invalid foundation unlocks");
        var col = new InteriorCollisions(game);
        foreach (string id in Unlocks)
        {
            var record=db.Find(id)!;
            var build=BuildingBuildData.From(record);
            if(build.Materials.Count==0) throw new InvalidDataException("No costs "+id);
            var placed=WorldObjectLayout.Building(db,record,"test",new(0,0,0),Quaternion.Identity,new BuildingState { WithInterior=true });
            foreach (var p in placed.Where(p=>p.Source.StringId.EndsWith("DorulakExpansion.mod")))
            {
                var geom=OgreMeshReader.ReadFile(CollisionPaths.Resolve(game,p.MeshPath)!);
                if(!geom.TriangleCorners().Any() || p.Material?.StringId!=Id(23) ||
                    (p.CollisionPath(false).Length>0 && col.Mesh(p.CollisionPath(false))==null))
                    throw new InvalidDataException("Invalid asset "+p.MeshPath);
            }
            if ((id==Hall || id==Tower) && !(placed.Any(p=>p.DoorIndex>=0) && placed.Any(p=>p.Floor==1&&p.Interior)
                && placed.Any(p=>p.Floor==2 && !p.Interior) && placed.Any(p=>p.Source.GetBool("is stairs"))))
                throw new InvalidDataException("Missing stationhouse parts");
            Console.WriteLine($"{build.Name}: {build.Category}, {build.VerticalPositionTolerance} vertical tolerance, {placed.Count} parts");
        }
        var tower=db.Find(Tower)!;
        var control=InteriorVolume.For(db,tower,"test",Vector3.Zero,Quaternion.Identity,col)!;
        if(control==null || !control.Contains(new(-16,76,36)) || control.Contains(new(-16,65,36)) ||
            control.FloorAt(new(-16,6,-50))!=0 || control.FloorAt(new(-16,60,-50))!=1 ||
            control.FloorNormal(new(-16,60,36),1,3)==null ||
            control.FloorAt(new(27.67f,14,-19.36f))!=0 || control.FloorAt(new(20.64f,55,-99.67f))!=1)
            throw new InvalidDataException("Control tower floor, balcony or stair mismatch");
        var approach=BuildingShape.GroundTriangles(db,tower,"test",Vector3.Zero,Quaternion.Identity,false,col);
        for(int z=-125;z<=210;z++)
            if(BuildingShape.TopOf(approach,new(-16,z)) is not {} surface ||
                Math.Abs(surface.Y-(5-Math.Max(0,z-58)*70f/154))>.1f)
                throw new InvalidDataException("Tower approach gap at "+z);
        var ground=BuildingShape.GroundTriangles(db,post,"test",Vector3.Zero,Quaternion.Identity,false,col);
        var room=InteriorVolume.For(db,post,"test",Vector3.Zero,Quaternion.Identity,col)!;
        if(room==null || !room.Contains(new(-16,20,-85)) || room.Contains(new(0,40,90)) ||
            room.FloorAt(new(-10,6,-50))!=0 || room.FloorAt(new(-10,60,-50))!=1 ||
            room.FloorAt(new(54,19,-49))!=0 || room.FloorAt(new(54,55,-121))!=1 ||
            room.FloorNormal(new(-16,60,-50),1,3)==null)
            throw new InvalidDataException("Invalid interior, stair or upper floor");
        for(int z=-162;z<=175;z++)
        {
            float expected=z<=22?5:5-(z-22)*70f/154;
            if(BuildingShape.TopOf(ground,new(-16,z)) is not {} hit || Math.Abs(hit.Y-expected)>.1f)
                throw new InvalidDataException("Broken approach at "+z);
        }
        var layout=layouts.Find(post,Workshop,false) ?? throw new InvalidDataException("Missing stationhouse layout");
        var items=layouts.Items(layout).ToList();
        if(items.Count!=layout.Instances.Count || items.Count(x=>x.Building.StringId=="200-PowerArmorFramework.mod")!=3 ||
            items.Count(x=>x.Building.StringId=="3470-otto.mod")!=5 ||
            items.Count(x=>x.Floor==1 && x.Building.StringId=="3460-otto.mod")!=3)
            throw new InvalidDataException("Workshop furniture or bench missing");
        foreach(var item in items)
        {
            var at=item.Position;
            bool bin=item.Building.StringId is "210-PowerArmorFramework.mod" or "211-PowerArmorFramework.mod" or
                "212-PowerArmorFramework.mod" or "213-PowerArmorFramework.mod" or "214-PowerArmorFramework.mod";
            if(bin)
            {
                // Low edge of the bin must clear the inclined stringer above it.
                float height=item.Building.StringId=="214-PowerArmorFramework.mod"?6.54f:9.22f;
                if(item.Floor!=0 || at.X!=40 || (-at.Z-8-21)*.5f-4<height || -at.Z>121)
                    throw new InvalidDataException("PAF storage clearance failure");
                continue;
            }
            if(!room.Contains(at) || room.FloorAt(new(at.X,5.2f+54*item.Floor,at.Z))!=item.Floor ||
                (at.X>35 && -at.Z>15 && -at.Z<134))
                throw new InvalidDataException("Furniture outside room or on stairs: "+item.Building+" at "+at);
        }
        Console.WriteLine($"DHN Workshop: {items.Count} objects, two floors, stair transition and entrance verified.");
    }
}
