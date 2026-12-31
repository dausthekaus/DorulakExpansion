using Meitou.Data;
using Meitou.Data.Fcs;

static class Expansion
{
    public const string Name = "DorulakExpansion";
    public const string Hunters = "1233-gamedata.base";
    public const string Modules = "1-" + Name + ".mod";
    public const string StationStock = "2-" + Name + ".mod";
    public const string Specialist = "3-" + Name + ".mod";
    public const string Station = "4-" + Name + ".mod";
    public const string Labs = "5-" + Name + ".mod";
    public const string LabTrader = "6-" + Name + ".mod";
    public const string LabStock = "7-" + Name + ".mod";
    public const string StormHouse = "3384-TwoStorey.mod";
    public static readonly string[] Requires = ["Dorulak.mod", "PowerArmorFramework.mod"];

    // weights on the squad's vendors list, relative to the other lists already there
    public static readonly Dictionary<string, int> Shops = new()
    {
        ["64655-rebirth.mod"] = 23,                         // Travel Gear
        ["50357-rebirth.mod"] = 28,                         // Travel and Repairs
        ["56184-rebirth.mod"] = 33,                         // Tech Hunter Shop
        ["1533776-__world reactios swamp.mod"] = 27,        // swamp Travel Gear
        ["56182-rebirth.mod"] = 2,                          // armour
        ["95739-__Mourn.mod"] = 12,                         // crossbows
        ["95787-rebirth.mod"] = 15,                         // Ranger Shop
        ["1533536-__world reactions Slavers.mod"] = 79,     // food-shortage variants
        ["1533589-__world reactions Slavers.mod"] = 5,
        ["1533539-__world reactions Slavers.mod"] = 21
    };

    public static FcsFile Build(GameDatabase vanilla, string[] modules, GameDatabase dependencies)
    {
        var file = new FcsFile
        {
            Description = "Tech Hunter equipment shops sell Power Armor Framework modules. "
                + "Recovered Power Armor, workbench research, a field test and Recovered Labs and the Dharian Expedition. Load after Dorulak and PowerArmorFramework in Meitou.",
            NextId = 89, Merge = new(1, 0, []), DeleteRequests = []
        };
        file.Dependencies.AddRange(LoadOrder.BaseFiles);
        file.Dependencies.AddRange(Requires);

        // Only vendor references, including Silent Servos. PAF creates the items in its data phase.
        file.Records.Add(Stock(Modules, "Dorulak - Tech Hunter modules", modules, 2));
        file.Records.Add(Stock(StationStock, "Dorulak - Station stock", modules, 48));
        file.Records.Add(Shop(Specialist, "Dorulak - Station specialist", "Dorulak Armory", StationStock));
        var station = Outpost(Station, "DHN Outpost Zeta", Specialist);
        file.Records.Add(station);
        Expedition.Add(file,vanilla);
        Captain.Add(file,vanilla);
        StationArmor.Add(file,dependencies);
        StationResidents.Add(file,station);
        var labs = Outpost(Labs, "Recovered Labs", LabTrader);
        file.Records.Add(labs);
        file.Records.Add(Shop(LabTrader, "Recovered Labs - Quartermaster", "Recovery Workshop", LabStock));
        file.Records.Add(Stock(LabStock, "Recovered Labs - Stock", modules, 12));
        Recovered.Add(file);
        Raider.Add(file,vanilla);
        LabResidents.Add(file, labs);
        DhnPost.Add(file, vanilla);
        Stationhouse.Add(file, vanilla);
        foreach (var (id, weight) in Shops)
        {
            var original = vanilla.Find(id);
            if (original?.Type != FcsRecordType.SquadTemplate || !original.GetBool("is trader") ||
                original.GetReferences("faction").Single().TargetStringId != Hunters ||
                original.GetReferences("vendors").Count == 0)
                throw new InvalidDataException($"Expected a Tech Hunter shop at {id}");
            file.Records.Add(new FcsRecord
            {
                StringId = id, Name = original.BaseName, RecordType = original.Type, Flags = 0x11,
                References = { ["vendors"] = [new(Modules, weight, 0, 0)] }
            });
        }
        return file;
    }

    static FcsRecord Stock(string id, string name, string[] modules, int count)
    {
        var pool = new FcsRecord { StringId = id, Name = name, RecordType = FcsRecordType.VendorList, Flags = 0x12 };
        pool.Ints["items count"] = count;
        pool.References["items"] = modules.Select(item => new FcsReference(item, 100, 0, 0)).ToList();
        if (id is LabStock or StationStock)
            pool.References["armours"] = Recovered.Pieces.Select(piece => new FcsReference(piece, id == LabStock ? 400 : 100, 0, 0)).ToList();
        if(id==StationStock)
        {
            pool.References["armours"].AddRange(StationArmor.Infantry.Concat(StationArmor.Recon)
                .Select(p=>new FcsReference(p,180,0,0)));
            pool.References["weapons"]=Expedition.Blades.Select(p=>new FcsReference(p,120,0,0)).ToList();
            pool.References["weapon manufacturers"]=[new(Expedition.Smith,100,0,0)];
            pool.References["crossbows"]=[new(Expedition.Crossbow,120,0,0)];
            pool.References["containers"]=Expedition.Packs.Select(p=>new FcsReference(p,140,0,0)).ToList();
        }
        return pool;
    }

    static FcsRecord Shop(string id, string name, string sign, string stock) => new()
    {
        StringId = id, Name = name,
        RecordType = FcsRecordType.SquadTemplate, Flags = 0x12,
        Bools = { ["is trader"] = true, ["public day"] = true, ["public night"] = false, ["dont multiply"] = true },
        Ints = { ["building designation"] = 1, ["vendors fill total amount"] = id == Specialist ? 48 : 12, ["crossbow levels"] = id == Specialist ? 3 : 1 },
        Floats = { ["vendors refresh time"] = 24, ["buy mult"] = 1 },
        Strings = { ["building name"] = sign, ["layout interior"] = id == LabTrader ? "Mechanical Shop" : "General Shop", ["layout exterior"] = "Armor Sign" },
        References =
        {
            ["faction"] = [new(id is Specialist or Station ? Expedition.Id : Hunters, 0, 0, 0)],
            ["building"] = [new(StormHouse, 0, 0, 0)],
            ["AI packages"] = [new("2824-gamedata.base", 0, 0, 0)],
            ["dialog leader"] = [new("2794-gamedata.base", 0, 0, 0)],
            ["dialog squad"] = [new("14354-Dialogue (4).mod", 0, 0, 0)],
            ["leader"] = [new(id == Specialist ? StationArmor.Merchant : "50388-rebirth.mod", 1, 0, 0)],
            ["squad"] = [new(id == Specialist ? StationArmor.Guard : "98560-rebirth.mod", 2, 2, 0)],
            ["vendors"] = [new(stock, 100, 0, 0)]
        }
    };

    static FcsRecord Outpost(string id, string name, string shop) => new()
    {
        StringId = id, Name = name, RecordType = FcsRecordType.Town, Flags = 0x12,
        Bools = { ["is public"] = true, ["is secret"] = false, ["residents override"] = true },
        Ints = { ["type"] = 1 },
        Floats = { ["town radius mult"] = 1, ["no-foliage range"] = 350 },
        References =
        {
            ["faction"] = [new(id is Specialist or Station ? Expedition.Id : Hunters, 0, 0, 0)],
            ["residents"] = [new(shop, 1, 5, 0)]
        }
    };
}
