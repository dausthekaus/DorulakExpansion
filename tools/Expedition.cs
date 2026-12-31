using Meitou.Data;
using Meitou.Data.Fcs;

// Native ownership records. No change to Tech Hunter diplomacy or Recovered Labs.
static class Expedition
{
    public const string Id="58-DorulakExpansion.mod", Power="59-DorulakExpansion.mod",
        Smith="60-DorulakExpansion.mod";
    public static readonly string[] Blades=["34-Dorulak.mod","35-Dorulak.mod","46-Dorulak.mod","58-Dorulak.mod"];
    public static readonly string[] Packs=["49-Dorulak.mod","50-Dorulak.mod"];
    public const string Crossbow="47-Dorulak.mod";
    public static readonly string[] Gear=[..StationArmor.Infantry,..StationArmor.Recon,..Blades,..Packs,Crossbow];
    public static void Add(FcsFile file, GameDatabase db)
    {
        var hunters=db.Find(Expansion.Hunters)!;
        var faction=new FcsRecord {StringId=Id, Name="Dharian Expedition", RecordType=FcsRecordType.Faction, Flags=0x12};
        foreach(var (k,v) in hunters.Ints) faction.Ints[k]=v;
        foreach(var (k,v) in hunters.Floats) faction.Floats[k]=v;
        foreach(var (k,v) in hunters.Bools) faction.Bools[k]=v;
        faction.Ints["roaming population"]=0;
        faction.Ints["default relation"]=0;
        foreach(var list in new[]{"dialog default","legal system","trade culture","races"})
            faction.References[list]=hunters.GetReferences(list)
                .Select(r=>new FcsReference(r.TargetStringId,r.Values.Value0,r.Values.Value1,r.Values.Value2)).ToList();
        file.Records.Add(faction);

        // The base Skeleton Smiths pool can roll Mk I. Use the expedition pool for the field test, captain and Zeta armory.
        file.Records.Add(new FcsRecord
        {
            StringId=Smith,Name="Dharian Expedition",RecordType=FcsRecordType.WeaponManufacturer,Flags=0x12,
            Strings={["company description"]="Issued by the armory at DHN Outpost Zeta."},
            Floats={["blunt damage mod"]=1,["cut damage mod"]=1,["price mod"]=1,["weight mod"]=1},
            Ints={["min cut damage"]=1},
            References={["weapon models"]=[new("1067-gamedata.base",55,100,0),new("930-gamedata.base",60,100,0)],
                ["weapon types"]=Blades.Select(p=>new FcsReference(p,100,100,0)).ToList()}
        });
    }
}
