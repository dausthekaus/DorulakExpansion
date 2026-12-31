using Meitou.Data;
using Meitou.Data.Fcs;
using Meitou.Data.Gameplay;
using Meitou.Data.World;
using Meitou.Data.Characters;
using Meitou.Simulation.Factions;
using Meitou.Simulation.Population;
using Meitou.Simulation.Items;
using static Recovered;

static class Raider
{
    public static readonly string[] Pieces = [Id(80),Id(81),Id(82),Id(83)];
    static readonly string Gang = Id(84);
    public static readonly string Squad = Id(88);
    static readonly string[] Modules = ["100-PowerArmorFramework.mod","101-PowerArmorFramework.mod","102-PowerArmorFramework.mod"];
    public static readonly Dictionary<string,int> Regions = new()
    {
        ["48456-Newwworld.mod"]=8, // Deadlands
        ["55938-rebirth.mod"]=4,  // Shem
        ["64810-rebirth.mod"]=1   // Grey Desert
    };

    public static void Add(FcsFile file, GameDatabase vanilla)
    {
        FcsRecord Create(int n,string name,FcsRecordType type)
        {
            var record = new FcsRecord {StringId=Id(n),Name=name,RecordType=type,Flags=0x12};
            file.Records.Add(record);
            return record;
        }
        var mat=Create(79,"Raider - Oxidised scrap",FcsRecordType.MaterialSpecsClothing);
        const string path="./mods/DorulakExpansion/Textures/Raider/Dorulak_Raider_";
        mat.Filenames["texture map"]=path+"D.dds";
        mat.Filenames["normal map"]=path+"N.dds";
        mat.Floats["specular mult"]=.23f;
        mat.Ints["material type"]=0;
        int[] weights=[17,9,4,6];
        float[] acid=[.4f,.25f,.1f,.25f];
        string[] notes=[
            "A plough blade, a pair of tanks and enough welds to hold them together. The pump rattles like a sack of teeth. An oily lining keeps the acid out.",
            "The pistons feed a little power back to the rig. When they seize up you have to drag the whole thing along.",
            "Sheet iron nailed over rubber. The soles still hold up in acid rain.",
            "A furnace mask with a strip of amber glass. Someone sealed the seams with pitch."];
        for(int i=0;i<4;i++)
        {
            var r=Recovered.Piece(i,true);
            r.Strings["description"]=notes[i];
            r.Floats["weight kg"]=weights[i];
            r.Floats["relative price mult"]=1.45f;
            r.Floats["cut def bonus"]*=.7f;
            r.Floats["blunt def bonus"]*=.7f;
            r.Floats["cut into stun"]=.52f;
            r.Ints["combat def bonus"]=0;
            r.Ints["weather protection0"]=2;
            r.Floats["weather protection amount"]=acid[i];
            r.References["part coverage"]=r.References["part coverage"].Select(c=>c with {Value0=c.Value0-10}).ToList();
            if(i==0)
            {
                r.Floats["athletics mult"]=.70f;
                r.Floats["dodge mult"]=.88f;
                r.Floats["stealth mult"]=.50f;
                // Native FCS spelling.
                r.Floats["asassination mult"]=.50f;
            }
            file.Records.Add(r);
        }
        var gang=Create(84,"Scrap Raiders",FcsRecordType.Faction);
        gang.Ints["fundamental type"]=8;
        gang.Ints["default relation"]=-100;
        gang.Ints["enemy classification"]=-10;
        gang.References["relations"]=[new("204-gamedata.base",-100,0,0)];
        gang.References["no-go zones"]=[new("42262-rebirth.mod",0,0,0)];
        gang.References["races"]=[new("17-gamedata.quack",100,0,0),new("18019-gamedata.base",60,0,0)];
        string[] weapons=["475-gamedata.base","474-gamedata.base","477-gamedata.base"];
        for(int i=0;i<Modules.Length;i++)
        {
            var npc=Create(85+i,"Scrap Raider",FcsRecordType.Character);
            npc.Ints["NPC class"]=8;
            npc.Ints["combat stats"]=29;
            npc.Ints["strength"]=52;
            npc.Ints["female chance"]=35;
            npc.Ints["stats randomise"]=4;
            npc.Ints["armour grade"]=1;
            npc.References["faction"]=[new(Gang,0,0,0)];
            npc.References["clothing"]=Pieces.Select(p=>new FcsReference(p,1,100,0)).ToList();
            npc.References["inventory"]=[new(Modules[i],1,100,0)];
            npc.References["weapons"]=[new(weapons[i],1,0,100)];
            npc.References["weapon level"]=[new("917-gamedata.base",100,0,0)];
        }
        var patrol=Create(88,"Scrap Raiders - scavenging patrol",FcsRecordType.SquadTemplate);
        patrol.Bools["dont multiply"]=true;
        patrol.Bools["patrol approaches towns"]=false;
        patrol.Ints["num random chars"]=1;
        patrol.Ints["num random chars max"]=2;
        patrol.References["choosefrom list"]=[new(Id(85),100,0,0),new(Id(86),100,0,0),new(Id(87),100,0,0)];
        patrol.References["faction"]=[new(Gang,0,0,0)];
        patrol.References["AI packages"]=[new("5201-gamedata.base",0,0,0)];
        // Integer weights. Preserve ratios between base patrols and leave density alone.
        foreach(var (id,factor) in Regions)
        {
            var region=vanilla.Find(id)!;
            var patch=new FcsRecord {StringId=id,Name=region.BaseName,RecordType=FcsRecordType.BiomeGroup,Flags=0x11};
            var entries=patch.References["homeless spawns"]=new();
            if(factor>1)
                foreach(var e in region.GetReferences("homeless spawns").Where(x=>x.Values.Value0>0))
                    entries.Add(new(e.TargetStringId,e.Values.Value0*factor,e.Values.Value1,e.Values.Value2));
            entries.Add(new(Squad,1,0,0));
            file.Records.Add(patch);
        }
    }

    public static void Verify(GameDatabase db,ItemFactory items,string sandbox)
    {
        foreach(var (stat,expected) in new[] {("athletics",.70f),("stealth",.50f),("asassination",.50f)})
        {
            var multipliers=Pieces.Select(id=>db.Find(id)!.GetFloat(stat+" mult"));
            if(!multipliers.SequenceEqual(new[]{expected,1f,1f,1f})) throw new Exception("Raider penalty "+stat);
        }
        foreach(var id in Regions.Keys)
        {
            var group=BiomeGroupData.From(db.Find(id)!);
            var sum=group.HomelessSpawns.Sum(s=>s.V0);
            if(sum<92 || group.HomelessSpawns.Single(s=>s.Id==Squad).V0!=1) throw new Exception("Spawn weights "+sum);
            Console.WriteLine($"Scrap Raiders in {db.Find(id)!.Name}: 1/{sum}");
        }
        var sizes=new HashSet<int>();
        var seen=new HashSet<string>();
        var template=SquadTemplate.From(db.Find(Squad)!);
        for(int i=0;i<128;i++)
        {
            var plan=SquadFactory.Plan(db,template,4,1234,(ulong)i);
            sizes.Add(plan.Members.Count);
            foreach(var m in plan.Members)
            {
                var npc=db.Find(m.RecordId)!;
                var kit=CharacterGenerator.Generate(db,sandbox,npc,i,null,db.Find(Gang));
                var inv=items.Build(npc,kit,1234,(ulong)i);
                if(!kit.Clothing.Select(p=>p.Record.StringId).ToHashSet().SetEquals(Pieces) || kit.Weapons.Count==0)
                    throw new Exception("Incomplete raider kit");
                seen.Add(inv.Items.Single(p=>p.Section=="main" && Modules.Contains(p.Record) && p.Quantity==1).Record);
            }
        }
        if(!sizes.SetEquals([1,2]) || !seen.SetEquals(Modules)) throw new Exception("Raider patrols or modules");
        Console.WriteLine("128 solo/pair patrols checked for armor, weapon and loose module per raider.");
    }
}
