using Meitou.Data.Fcs;
using static Meitou.Data.Fcs.FcsRecordType;

static class Recovered
{
    const string Root = "./mods/DorulakExpansion/";
    public static string Id(int i) => $"{i}-DorulakExpansion.mod";
    public static readonly string[] Pieces = [Id(10), Id(11), Id(12), Id(13)];
    public static readonly string[] Parts = ["Cuirass", "Greaves", "Boots", "Helmet"];

    static FcsRecord Record(int id, string name, FcsRecordType type) =>
        new() { Name = name, RecordType = type, StringId = Id(id), Flags = 0x12 };

    public static void Add(FcsFile file)
    {
        var material = Record(8, "Recovered - Chipped enamel", MaterialSpecsClothing);
        material.Floats["specular mult"] = .31f;
        material.Ints["material type"] = 0;
        material.Filenames["texture map"] = Root + "Textures/Recovered/Dorulak_Recovered_D.dds";
        material.Filenames["normal map"] = Root + "Textures/Recovered/Dorulak_Recovered_N.dds";
        file.Records.Add(material);
        var tech = Record(9, "Recovered Power Armor", Research);
        tech.Strings["category"] = "Smithing";
        tech.Strings["description"] = "Rebuild all four pieces of a salvaged Second Empire suit at the Power Armor Workbench.";
        tech.Ints["level"] = 5;
        tech.Ints["time"] = 8;
        tech.Floats["production mult"] = tech.Floats["repeat mult"] = 1;
        tech.References["requirements"] = [new("221-PowerArmorFramework.mod", 0, 0, 0)];
        tech.References["cost"] = [new("43953-rebirth.mod", 1, 0, 0)];
        tech.References["enable armour"] = Pieces.Select(p => new FcsReference(p, 0, 0, 0)).ToList();
        file.Records.Add(tech);
        for (int i = 0; i < Pieces.Length; i++) file.Records.Add(Piece(i));

        var hero = Record(14, "Salvager", Character);
        hero.Bools["named"] = true;
        hero.Ints["armour grade"] = 3;
        hero.Ints["combat stats"] = 1;
        hero.Ints["female chance"] = 50;
        hero.Ints["NPC class"] = 9;
        hero.Floats["faction importance"] = 1;
        hero.References["clothing"] = Pieces.Select(p => new FcsReference(p, 1, 100, 0)).ToList();
        hero.References["weapons"] = [new("58-Dorulak.mod", 1, 0, 100)];
        hero.References["weapon level"] = [new(Expedition.Smith, 100, 0, 0)];
        hero.References["dialogue package player"] = [new("5369-gamedata.base", 0, 0, 0)];
        hero.References["personality"] = [new("17196-Dialogue.mod", 0, 0, 0)];
        file.Records.Add(hero);
        var squad = Record(15, "Recovered - Salvager", SquadTemplate);
        squad.Bools["dont multiply"] = true;
        squad.References["leader"] = [new(Id(14), 1, 0, 0)];
        file.Records.Add(squad);
        var start = Record(16, "Recovered Power Armor - Field Test", NewGameStartoff);
        start.Ints["money"] = 1000;
        start.Strings["style"] = "RPG";
        start.Strings["difficulty"] = "Default";
        start.Strings["description"] = "Start alone at the Hub with a complete suit of recovered Second Empire power armor, a Mk II or Mk III DHK-1 katana and 1,000 cats.";
        start.References["squad"] = [new(Id(15), 0, 0, 0)];
        start.References["town"] = [new("18919-Newwworld.mod", 0, 0, 0)];
        file.Records.Add(start);
    }

    internal static FcsRecord Piece(int i, bool raider = false)
    {
        int[] slots = [5, 6, 9, 3], widths = [4, 4, 4, 3], heights = [6, 5, 2, 3], weights = [10, 5, 3, 3];
        float[] cut = [.085f, .048f, .043f, .077f], blunt = [.092f, .051f, .044f, .076f];
        string[] notes = [
            "This ancient breastplate dates back to the Second Empire. Two exposed feeds loop from a salvaged power unit into the ribs. The wraps leave both hands free.",
            "Most of the original thigh plates are missing. Someone has carefully stitched up the trousers and buckled a pair of mismatched knee cups over them.",
            "Utility boots with scavenged toe caps and a thick, easily replaced tread.",
            "Two round filters sit below a dark strip of glass. The battered casing still seals against dust storms."
        ];
        var part = Parts[i];
        var series = raider ? "Raider" : "Recovered";
        var r = Record((raider ? 80 : 10) + i, series + " Power Armor - " + part, Armour);
        r.Strings["description"] = notes[i];
        r.Strings["class name"] = i == 0 ? "Medium" : "Light";
        r.Ints["class"] = i == 0 ? 2 : 1;
        r.Ints["slot"] = slots[i];
        r.Ints["inventory footprint width"] = widths[i];
        r.Ints["inventory footprint height"] = heights[i];
        r.Ints["material type"] = i is 0 or 3 ? 2 : 1;
        r.Ints["value"] = 100;
        r.Ints["combat def bonus"] = i == 0 ? 2 : 0;
        r.Bools["has collision"] = r.Bools["dont colorise"] = true;
        r.Bools["auto icon image"] = false;
        r.Bools["hide hair"] = r.Bools["hide beard"] = i == 3;
        r.Ints["hide parts"] = i == 0 ? 7 : 0;
        r.Ints["hide stump"] = 0;
        r.Floats["weight kg"] = weights[i];
        r.Floats["boot height"] = i == 2 ? .55f : 0;
        r.Floats["relative price mult"] = 3.5f;
        r.Floats["fabrics amount"] = .2f;
        r.Floats["hardness"] = 20;
        r.Floats["cut def bonus"] = cut[i];
        r.Floats["blunt def bonus"] = blunt[i];
        r.Floats["cut into stun"] = .34f;
        foreach (string stat in new[] { "asassination", "athletics", "combat speed", "damage output", "dexterity",
            "dodge", "fist injury", "pierce def", "ranged skill", "stealth" }) r.Floats[stat + " mult"] = 1;
        r.Floats["stealth mult"] = i == 0 ? .9f : 1;
        if (i == 3)
        {
            r.Ints["weather protection0"] = 1;
            r.Floats["weather protection amount"] = 1;
        }
        string prefix = Root + $"Meshes/{series}/Dorulak_{series}_" + part + "_";
        r.Filenames["mesh"] = prefix + "Male.mesh";
        r.Filenames["mesh female"] = prefix + "Female.mesh";
        r.Filenames["icon"] = Root + $"icons/{series.ToLowerInvariant()}_" + part.ToLowerInvariant() + ".png";
        r.References["material"] = [new(Id(raider ? 79 : 8), 0, 0, 0)];
        r.References["color"] = [new("3984-gamedata.base", 0, 0, 0)];
        FcsReference Cover(int id, int percent) => new(id + "-gamedata.quack", percent, i == 0 ? 100 : 0, 0);
        r.References["part coverage"] = i switch
        {
            0 => [Cover(28, 65), Cover(29, 65), Cover(100, 85), Cover(101, 95)],
            1 => [Cover(30, 72), Cover(31, 72)],
            2 => [Cover(30, 25), Cover(31, 25)],
            _ => [Cover(32, 100)]
        };
        return r;
    }
}
