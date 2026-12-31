using Meitou.Data.Fcs;
using static Expansion;

static class LabResidents
{
    public const string Tower = "4104-D-TwoStorey.mod", Shack = "4092-TwoStorey.mod";
    public const string OutpostIII = "727-gamedata.base", Bar = "21-DorulakExpansion.mod";
    public const string Barracks = "17-DorulakExpansion.mod", Robotics = "18-DorulakExpansion.mod",
        Power = "19-DorulakExpansion.mod", Batteries = "20-DorulakExpansion.mod";

    public static void Add(FcsFile file, FcsRecord town)
    {
        // The quartermaster has priority 5. Priorities 3, 2 and 1 claim the identical
        // shacks in level handle order, starting with the one next to the Storm House.
        FcsRecord Home(string id, int priority, string name, string building, int designation, string layout)
        {
            var home = new FcsRecord
            {
                StringId = id, Name = "Recovered Labs - " + name, RecordType = FcsRecordType.SquadTemplate, Flags = 0x12,
                Strings = { ["building name"] = name, ["layout interior"] = layout },
                Ints = { ["building designation"] = designation },
                Bools = { ["dont multiply"] = true, ["public day"] = true },
                References = { ["faction"] = [new(Hunters, 0, 0, 0)], ["building"] = [new(building, 0, 0, 0)] }
            };
            file.Records.Add(home);
            town.References["residents"].Add(new(id, 1, priority, 0));
            return home;
        }

        // Claim the s-III before the robotics shop, which also fits this building.
        var bar = Home(Bar, 5, "Spare Parts Bar", OutpostIII, 3, "Bar");
        ConfigureBar(bar,"1187-gamedata.base","98560-rebirth.mod");
        town.References["bar squads"] = [new("44859-rebirth.mod", 1, 100, 0)]; // Tech Hunter drifters

        var guard = Home(Barracks, 4, "Tech Hunter Barracks", Tower, 2, "Barracks 2");
        guard.References["AI packages"] = [new("65865-rebirth.mod", 0, 0, 0)]; // patrol town 24hr
        guard.References["squad"] = [new("98560-rebirth.mod", 9, 9, 0)];
        guard.Ints["crossbow levels"] = 2;

        var clinic = Home(Robotics, 3, "Robotics Workshop", Shack, 1, "Robotics Shop");
        clinic.Strings["layout exterior"] = "Mechanical Sign";
        clinic.Bools["is trader"] = clinic.Bools["public night"] = clinic.Bools["public beds"] = true;
        clinic.Ints["bed usage cost"] = 500;
        clinic.Ints["robotics levels"] = 3;
        clinic.Ints["vendors fill total amount"] = 25;
        clinic.Floats["vendors refresh time"] = 24;
        clinic.Floats["buy mult"] = 1;
        clinic.References["leader"] = [new("64666-rebirth.mod", 1, 0, 0)]; // Skeleton Doctor
        clinic.References["AI packages"] = [new("3108-gamedata.base", 0, 0, 0)];
        clinic.References["vendors"] = [new("64678-rebirth.mod", 100, 0, 0), new("95772-rebirth.mod", 120, 0, 0)];

        // Kenshi utility rooms are unstaffed resident templates.
        Home(Power, 2, "Power Station", Shack, 6, "Power Station");
        Home(Batteries, 1, "Battery Station", Shack, 6, "Battery Station");
    }

    public static void ConfigureBar(FcsRecord bar,string bartender,string guard)
    {
        bar.Strings["layout exterior"] = "Bar Sign";
        bar.Bools["is trader"] = bar.Bools["public night"] = bar.Bools["public beds"] = true;
        bar.Ints["bed usage cost"] = 200;
        bar.Ints["vendors fill total amount"] = 70;
        bar.Floats["vendors refresh time"] = 24;
        bar.Floats["buy mult"] = 1;
        bar.References["leader"] = [new(bartender, 1, 0, 0)]; // Barman
        bar.References["squad"] = [new(guard, 1, 1, 0)]; // Tech Hunter Guard
        bar.References["AI packages"] = [new("3108-gamedata.base", 0, 0, 0)]; // Shop-24hr
        bar.References["vendors"] = [new("1973-gamedata.base", 100, 0, 0), new("44862-rebirth.mod", 35, 0, 0)];
    }
}
