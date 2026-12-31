using Meitou.Data;
using Meitou.Data.Characters;
using Meitou.Data.Fcs;
using Meitou.Data.Gameplay;
using static Expansion;

static class StationArmor
{
    public const string Guard="52-DorulakExpansion.mod", Gate="53-DorulakExpansion.mod",
        Scout="54-DorulakExpansion.mod", Machinist="55-DorulakExpansion.mod",
        Merchant="56-DorulakExpansion.mod", Bartender="57-DorulakExpansion.mod";
    static readonly Dictionary<string,string> Roles=new()
    {
        [Guard]="98560-rebirth.mod", [Gate]="1534421-rebirth.mod", [Scout]="50387-rebirth.mod",
        [Machinist]="50389-rebirth.mod", [Merchant]="50388-rebirth.mod", [Bartender]="1187-gamedata.base"
    };
    public static readonly string[] Infantry=Enumerable.Range(36,4).Select(n=>$"{n}-Dorulak.mod").ToArray();
    public static readonly string[] Recon=Enumerable.Range(51,4).Select(n=>$"{n}-Dorulak.mod").ToArray();
    static string[] Suit(string role) => role is Guard or Gate ? Infantry : Recon;

    static FcsReference Link(GameReference r) =>
        new(r.TargetStringId,r.Values.Value0,r.Values.Value1,r.Values.Value2);

    public static void Add(FcsFile file,GameDatabase db)
    {
        foreach(var (id,original) in Roles)
        {
            var src=db.Find(original)!;
            var role=new FcsRecord { StringId=id, Name=id switch { Guard=>"Dharian Guard", Gate=>"Dharian Gate Guard", Scout=>"Dharian Scout", Machinist=>"Dharian Machinist", Merchant=>"Dharian Armorer", _=>"Dharian Bartender" }, RecordType=FcsRecordType.Character, Flags=0x12 };
            foreach(var (k,v) in src.Bools) role.Bools[k]=v;
            foreach(var (k,v) in src.Ints) role.Ints[k]=v;
            foreach(var (k,v) in src.Floats) role.Floats[k]=v;
            foreach(var (k,v) in src.Strings) role.Strings[k]=v;
            foreach(var (k,v) in src.Vector3S) role.Vector3S[k]=v;
            foreach(var (k,v) in src.Vector4S) role.Vector4S[k]=v;
            foreach(var list in src.ReferenceLists.Where(k=>k!="clothing"))
                role.References[list]=src.GetReferences(list).Select(Link).ToList();
            var pieces=Suit(id);
            role.References["clothing"]=pieces.Select(p=>new FcsReference(p,1,100,0)).ToList();
            // Preserve relative Tech Hunter race weights among wearers of the complete set.
            role.References["race"]=db.Find(Hunters)!.GetReferences("races").Where(entry=>{
                var race=db.Find(entry.TargetStringId)!;
                return entry.Values.Value0>0 && !race.GetBool("no hats") && !race.GetBool("no shoes") &&
                    pieces.All(p=>RaceLimiter.Allows(db.Find(p)!,race));
            }).Select(Link).ToList();
            if(role.References["race"].Count==0) throw new InvalidDataException("No compatible race for "+id);
            if(id==Guard) Console.WriteLine("Full suit races: "+string.Join(", ",role.References["race"].Select(r=>db.Find(r.TargetStringId)!.Name)));
            file.Records.Add(role);
        }
    }

    public static void Verify(GameDatabase db,string root,string id)
    {
        var role=db.Find(id)!;
        var src=db.Find(Roles[id])!;
        foreach(var list in src.ReferenceLists.Where(k=>k!="clothing" && k!="race"))
            if(!role.GetReferences(list).SequenceEqual(src.GetReferences(list)))
                throw new InvalidDataException($"Changed {list} on {role.Name}");
        foreach(var race in role.GetReferences("race"))
        foreach(bool female in new[]{false,true})
        {
            var kit=CharacterGenerator.Generate(db,root,role,42,female,db.Find(Expedition.Id),[race]);
            if(!kit.Clothing.Select(c=>c.Record.StringId).ToHashSet().SetEquals(Suit(id)))
                throw new InvalidDataException($"Incomplete suit on {role.Name} / {race.TargetStringId}");
        }
    }
}
