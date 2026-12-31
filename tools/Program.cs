using System.Text.Json;
using Meitou.Content;
using Meitou.Data;
using Meitou.Data.Fcs;
using Meitou.Data.Characters;
using Meitou.Data.Ogre;
using Meitou.Data.Gameplay;
using Meitou.Data.Gameplay.Economy;
using Meitou.Data.Gameplay.Construction;
using Meitou.Data.World;
using Meitou.Modding;
using Meitou.Simulation.Items;
using Meitou.Simulation.Population;
using Meitou.Simulation.Trading;
using static Expansion;

static void Check(bool ok, string message)
{
    if (!ok) throw new InvalidDataException(message);
}

if (args.Length != 0 && args is not ["--station" or "--labs", _])
    throw new ArgumentException("Usage: ./build.sh [--station|--labs /path/to/zone.X.Y.zone]");
var root = Environment.GetEnvironmentVariable("KENSHI_PATH")!;
var game = GameInstall.Open(root);
var order = LoadOrder.BaseGame(game);
var vanilla = GameDatabase.Load(order);
var installed = ModList.Discover(game);
var deps = Requires.Select(file => installed.Single(m => m.Name + ".mod" == file)).ToArray();
foreach (var mod in deps) order.Entries.Add(new LoadOrderEntry(mod.Name + ".mod", mod.Path));
var framework = deps.Single(m => m.Name == "PowerArmorFramework");
using var registry = JsonDocument.Parse(File.ReadAllBytes(Path.Combine(framework.Folder, "powerarmor.json")));
var modules = registry.RootElement.GetProperty("modules").EnumerateArray()
    .Select(m => m.GetProperty("record").GetString()!).ToArray();
Check(modules.Length > 0 && modules.Distinct().Count() == modules.Length && modules.Contains("32-Dorulak.mod"),
    "Expected unique PAF module IDs including Dorulak Silent Servos.");

var filename = Name + ".mod";
var target = Path.Combine("mod", Name, filename);
var staging = Directory.CreateTempSubdirectory("dorulak-build-");
try
{
    // PAF discovers enabled JSON packs by folder. Keep test discovery independent of the live deployment.
    var sandbox = Path.Combine(staging.FullName, "steamapps/common/Kenshi");
    var addon = Path.Combine(sandbox, "mods", Name);
    Directory.CreateDirectory(addon);
    Directory.CreateSymbolicLink(Path.Combine(sandbox, "data"), Path.Combine(root, "data"));
    foreach (var dep in deps) Directory.CreateSymbolicLink(Path.Combine(sandbox, "mods", dep.Name), dep.Folder);
    File.Copy(Path.Combine(root, "resources.cfg"), Path.Combine(sandbox, "resources.cfg"));
    Environment.SetEnvironmentVariable("KENSHI_PATH", sandbox);
    var path = Path.Combine(addon, filename);
    File.Copy(Path.Combine("mod", Name, "powerarmor.json"), Path.Combine(addon, "powerarmor.json"));
    FcsWriter.WriteFile(Build(vanilla, modules, GameDatabase.Load(order)), path);
    var patch = FcsReader.ReadFile(path);
    Check(patch.Dependencies.SequenceEqual(LoadOrder.BaseFiles.Concat(Requires)), "Missing dependencies");
    Check(patch.Records.Count == Shops.Count + 92 && patch.Records.All(r => r.Instances.Count == 0 &&
        (r.IsModified ? r.RecordType == FcsRecordType.BiomeGroup
            ? Raider.Regions.ContainsKey(r.StringId) && r.References.Count==1 && r.References["homeless spawns"].Last().TargetStringId==Raider.Squad
            : r.StringId == Stationhouse.Research
            ? r.RecordType == FcsRecordType.Research && r.References.Count == 1 && r.References.ContainsKey("enable buildings")
            : Shops.ContainsKey(r.StringId) && r.RecordType == FcsRecordType.SquadTemplate &&
            r.References.Count == 1 && r.References["vendors"].Single().TargetStringId == Modules :
            r.StringId.EndsWith("-" + filename) && r.RecordType is FcsRecordType.VendorList or FcsRecordType.Town or FcsRecordType.SquadTemplate
                or FcsRecordType.MaterialSpecsClothing or FcsRecordType.Armour or FcsRecordType.Research or FcsRecordType.Character or FcsRecordType.NewGameStartoff
                or FcsRecordType.Dialogue or FcsRecordType.DialogueLine or FcsRecordType.AiPackage or FcsRecordType.Faction or FcsRecordType.WeaponManufacturer or FcsRecordType.Building or FcsRecordType.BuildingPart or FcsRecordType.MaterialSpec)),
        "Unexpected override, placement or equipment record");
    Captain.WriteBody(vanilla,root,sandbox);
    foreach (var asset in patch.Records.SelectMany(r => r.Filenames.Values))
    {
        if (DhnPost.IsNativeCollision(vanilla, asset)) continue;
        Check(asset.StartsWith("./mods/" + Name + "/"), "Unexpected dependency asset");
        var file = Path.GetFileName(asset);
        if(asset.EndsWith("Maria.bod2")) continue;
        var source = Path.Combine("art", asset.EndsWith(".png") ? "icons" : "Assets", file);
        var dest = Path.Combine(sandbox, asset);
        Directory.CreateDirectory(Path.GetDirectoryName(dest)!);
        File.Copy(source, dest);
    }
    order.Entries.Add(new LoadOrderEntry(filename, path));
    var sandboxPaf = ModList.Discover(GameInstall.Open(sandbox)).Single(m => m.Name == framework.Name);
    var host = ModHost.Prepare([sandboxPaf]);
    var db = GameDatabase.Load(order, d => host.EditData(d, new HashSet<string> { framework.Name }));
    Check(host.Notices.Count == 0 && db.Issues.Count == 0, string.Join("\n", db.Issues.Cast<object>().Concat(host.Notices.Cast<object>())));
    foreach (var r in patch.Records)
        foreach (var link in r.References.Values.SelectMany(list => list))
            Check(db.Find(link.TargetStringId) != null, $"Unresolved {r} -> {link.TargetStringId}");
    foreach (var id in new[] { Modules, StationStock, LabStock })
    {
        var entries = VendorList.From(db, db.Find(id)!).Entries;
        var expected = id == Modules ? modules : modules.Concat(Recovered.Pieces).ToArray();
        if(id==StationStock) expected=[..expected,..Expedition.Gear];
        Check(entries.Count == expected.Length && entries.Select(e => e.Id).ToHashSet().SetEquals(expected)
            && entries.All(e => e.Weight > 0), $"Wrong stock in {id}");
    }

    Captain.Verify(db,sandbox);
    var data = PopulationData.Create(db, []);
    host.Start(new ModHostOptions([sandboxPaf], db, data, () => null));
    Raider.Verify(db,data.Items,sandbox);
    Check(host.Mods.Count == 1 && host.Notices.Count == 0, "PAF initialization failed: " + string.Join(", ", host.Notices));
    var options = MachineData.From(db, db.Find("200-PowerArmorFramework.mod")!)!.Craft!.Options;
    var research = ResearchData.From(db.Find(Recovered.Id(9))!);
    var start = NewGameStart.From(db.Find(Recovered.Id(16))!);
    var leader = SquadTemplate.From(db.Find(start.Squad.Single().Id)!).Leader!.Value.Id;
    var levels=Enumerable.Range(0,24).Select(i=>CharacterGenerator.Generate(db,sandbox,leader,i).Weapons
        .Single(w=>w.Weapon.StringId=="58-Dorulak.mod").Level).ToHashSet();
    Check(levels.SetEquals([55,60]),"Unexpected field test weapon grades");
    Console.WriteLine("Field test DHK-1 verified at Mk II and Mk III");
    var gear = db.Find(leader)!.GetReferences("clothing");
    Check(research.Requirements.Single() == "221-PowerArmorFramework.mod" && start.Towns.Single().Id == "18919-Newwworld.mod",
        "Research prerequisite or field test location missing");
    foreach (var id in Recovered.Pieces)
        Check(options.Count(o => o.Kind == CraftKind.Armour && o.Item == id) == 1 &&
            research.EnableCrafts.Any(c => c.Id == id) && gear.Count(g => g.TargetStringId == id) == 1 &&
            data.Items.Create(id, 1, 65)?.Type == FcsRecordType.Armour, $"Missing recipe or starting item {id}");
    foreach (bool female in new[] { false, true })
    {
        var kit = CharacterGenerator.Generate(db, sandbox, leader, 33, female);
        Check(kit.Clothing.Select(p => p.Record.StringId).ToHashSet().SetEquals(Recovered.Pieces)
            && kit.Weapons.Any(w => w.Weapon.StringId == "58-Dorulak.mod"), "Incomplete field test loadout");
        foreach (string id in Recovered.Pieces.Concat(Raider.Pieces))
        {
            var r = db.Find(id)!;
            string meshPath = Path.Combine(sandbox, r.GetPath(female ? "mesh female" : "mesh"));
            var mesh = OgreMeshReader.ReadFile(meshPath);
            var sub = mesh.SubMeshes.Single();
            var vertices = (sub.UseSharedVertices ? mesh.SharedVertexData : sub.VertexData)!;
            var skin = sub.UseSharedVertices ? mesh.BoneAssignments : sub.BoneAssignments;
            var groups = skin.GroupBy(a => a.VertexIndex);
            Check(mesh.TriangleCorners().Length == sub.Indices.Indices.Length && vertices.VertexCount is > 0 and < 65536 &&
                groups.Count() == vertices.VertexCount && groups.All(g => g.Count() <= 4 && Math.Abs(g.Sum(a => a.Weight)-1) < .00001f)
                && skin.All(a => a.BoneIndex < 30 && a.Weight > 0 && a.Weight <= 1) &&
                vertices.Elements.Where(e => e.Type.ToString().StartsWith("Float")).All(e => vertices.ReadFloats(e).All(float.IsFinite)),
                $"Invalid geometry in {meshPath}");
            Check(File.Exists(Path.Combine(sandbox, r.GetPath("icon"))), $"Missing icon for {id}");
        }
    }
    Console.WriteLine("Recovered suit: all four workbench recipes, research and field test equipment verified.");
    var faction = data.FactionIndex(Hunters);
    var expeditionIndex=data.FactionIndex(Expedition.Id);
    Check(expeditionIndex>=0 && expeditionIndex!=faction && data.Factions[expeditionIndex].Name=="Dharian Expedition","Missing faction");
    var stationTrader=new Trader(-1,expeditionIndex);
    var trader = new Trader(-1, faction);
    var market = new Market(data, 81);
    var tables = new VendorTables();
    var prices = modules.Select(id => market.UnitPrice(data.Items.Create(id)!, false, trader, faction)).ToArray();
    Check(prices.Min() > 0, "Free module");
    Console.WriteLine($"{modules.Length} modules, {prices.Min()}–{prices.Max()} cats in test market");
    foreach (var (id, weight) in Shops)
    {
        var squad = SquadTemplate.From(db.Find(id)!);
        var before = SquadTemplate.From(vanilla.Find(id)!);
        Check(squad.Vendors.SequenceEqual(before.Vendors.Append(new RecordLink(Modules, weight, 0, 0)))
            && squad.VendorsFillTotalAmount == before.VendorsFillTotalAmount && squad.VendorsRefreshTime == before.VendorsRefreshTime,
            $"Changed existing stock settings at {id}");
        TestStock(squad, new Shop { Terms = trader, Building = "test" });
    }

    // A temporary Storm House exercises assignment and the stock containers without shipping any map data.
    var house = db.Find(StormHouse)!;
    var interiors = new GameDatabase();
    foreach (var layer in new[] { "", "Newwworld", "Dialogue", "rebirth" })
    {
        var file = Path.Combine(root, "data/newland/leveldata", layer, "interiors.level");
        interiors.Apply(FcsReader.ReadFile(file), file);
    }
    Stationhouse.Layout(Path.Combine(addon, "leveldata"));
    var layoutFile = Path.Combine(addon,"leveldata","interiors.level");
    interiors.Apply(FcsReader.ReadFile(layoutFile),layoutFile);
    var layouts = new BuildingLayouts(db, interiors);
    Stationhouse.Verify(db,GameInstall.Open(sandbox),layouts);
    DhnPost.Verify(db, GameInstall.Open(sandbox), layouts);
    // Run the same housing pass as a fresh world using the player's actual saved placements.
    var mapped = WorldLevelData.Load(Path.Combine("mod", Name, "leveldata"), Array.Empty<string>());
    var site = mapped.Towns().Single(t => t.TownId == Labs);
    // Build a temporary stationhouse with a real level state. This does not edit the zone.
    var sample = mapped.Buildings().First(b => b.BuildingId == StormHouse) with
        { BuildingId = Stationhouse.Hall, InteriorLayout = "DHN Workshop", ExteriorLayout = "" };
    var probe = new TownBuildingBuilder(db, mapped, layouts, (_, _) => 0).Build(sample);
    Check(probe is { } spot && spot.Item2.Beds == 3 && spot.Item2.LayoutBuildings.Count == 39 &&
        spot.Item2.LayoutBuildings.Any(b => b.RecordId == "200-PowerArmorFramework.mod"), "Workshop placement incomplete");
    ResidentRuins.Apply(db, mapped, layouts);
    var homes = TownBuildings.Build(db, mapped, layouts, (_, _) => 0)[site.InstanceId];
    var stationId=mapped.Towns().Single(t=>t.TownId==Station).InstanceId;
    var stationHomes=TownBuildings.Build(db,mapped,layouts,(_,_)=>0)[stationId]
        .Where(h=>h.ResidentsTemplate.Length>0).ToDictionary(h=>h.ResidentsTemplate);
    int infantry=0,recon=0;
    foreach(var (id,h) in stationHomes)
    {
        var squad=SquadTemplate.From(db.Find(id)!);
        var plan=Meitou.Simulation.Factions.SquadFactory.Plan(db,squad,1,1234,19);
        Check(plan.Members.Count(m=>m.RecordId==Captain.Maria)==(id==StationResidents.Watch?1:0),"Captain assignment");
        foreach(var member in plan.Members)
        {
            if(member.RecordId==Captain.Maria){recon++;continue;}
            StationArmor.Verify(db,root,member.RecordId);
            if(member.RecordId is StationArmor.Guard or StationArmor.Gate) infantry++; else recon++;
        }
        Console.WriteLine($"Station staff {id}: {string.Join(", ",plan.Members.Select(m=>db.Find(m.RecordId)!.Name))}");
        Check(plan.TotalMembers==(id switch { Expedition.Power=>0, Specialist or StationResidents.Crew or StationResidents.Watch=>3, _=>2 }),"Unexpected station squad "+id);
        Console.WriteLine($"Station {h.InstanceId}: {h.Name} / {h.InteriorLayout}, {h.LayoutBuildings.Count} fixtures, {h.Beds} beds");
        Check(h.BuildingId==squad.Building?.Id && h.InteriorLayout==squad.LayoutInterior &&
            h.LayoutBuildings.Count>0 && !h.Destroyed && squad.Faction==Expedition.Id,"Invalid home "+id);
    }
    Check(infantry==8 && recon==7,"Unexpected station suit counts");
    Console.WriteLine($"Station armor verified: {infantry} Infantry, {recon} Recon");
    Check(stationHomes.Count==7 && stationHomes[StationResidents.Gate].Beds==2 &&
        stationHomes[StationResidents.Lodging].Beds==2 && stationHomes[StationResidents.Watch].Beds==2 &&
        stationHomes[StationResidents.Watch].LayoutBuildings.Count(x=>x.RecordId=="3470-otto.mod")==4 &&
        stationHomes[StationResidents.Crew].LayoutBuildings.Count(x=>x.RecordId=="200-PowerArmorFramework.mod")==3 &&
        stationHomes[StationResidents.Crew].Beds==3 &&
        stationHomes[Expedition.Power].Generators==5 && stationHomes[StationResidents.Bar].Beds>=13 &&
        Shop.ForBuilding(stationHomes[StationResidents.Bar],stationTrader)!=null &&
        PopulationSystem.BarEntries(TownData.From(db.Find(Station)!),data.Factions[expeditionIndex]).Any(e=>e.Id=="44859-rebirth.mod"),
        "Station facilities incomplete");
    TestStock(SquadTemplate.From(db.Find(Specialist)!),Shop.ForBuilding(stationHomes[Specialist],stationTrader)!);
    var roles = homes.Where(h => h.ResidentsTemplate.Length > 0).ToDictionary(h => h.ResidentsTemplate);
    Check(roles.Count == 6, $"Expected six Recovered Labs homes, got {roles.Count}");
    foreach (var (id, building) in roles)
    {
        var squad = SquadTemplate.From(db.Find(id)!);
        Check(squad.Building?.Id == building.BuildingId && squad.Faction == Hunters && !building.Destroyed &&
            building.InteriorLayout == squad.LayoutInterior && building.LayoutBuildings.Count > 0 &&
            (squad.LayoutExterior == "" || building.ExteriorLayouts.Contains(squad.LayoutExterior)), $"Invalid home for {id}");
        Console.WriteLine($"{building.InstanceId} {building.Name} / {building.InteriorLayout} at {building.Position}");
    }
    int Count(string role, string name) => roles[role].LayoutBuildings.Count(piece => db.Find(piece.RecordId)?.Name == name);
    Check(roles[LabResidents.Barracks].Beds >= 9 && Count(LabResidents.Barracks, "Training Dummy MkIII") == 4, "Barracks incomplete");
    Check(roles[LabResidents.Power].Generators == 5 && Count(LabResidents.Batteries, "Battery Bank") == 6, "Missing power equipment");
    Check(Count(LabResidents.Robotics, "Skeleton Repair Bed") == 1 && Count(LabResidents.Robotics, "Robotics Bench") == 1,
        "Robotics workshop incomplete");
    var bar = roles[LabResidents.Bar];
    var barRecord = db.Find(LabResidents.Bar)!;
    var bartender = SquadTemplate.From(barRecord);
    Check(bar.BuildingId == LabResidents.OutpostIII && bartender.BuildingDesignation == 3 &&
        bartender.Leader?.Id == "1187-gamedata.base" && bartender.HasShop && bartender.PublicDay &&
        barRecord.GetBool("public night") && barRecord.GetBool("public beds") && barRecord.GetInt("bed usage cost") == 200 &&
        Count(LabResidents.Bar, "Bed") == 13 && Count(LabResidents.Bar, "Shop Counter") == 3 &&
        layouts.Find(db.Find(bar.BuildingId)!, bartender.LayoutExterior) != null &&
        PopulationSystem.BarEntries(TownData.From(db.Find(Labs)!), data.Factions[faction]).Any(e => e.Id == "44859-rebirth.mod"),
        "Incomplete Outpost s-III bar or missing patrons");
    var tavern = Shop.ForBuilding(bar, trader) ?? throw new InvalidDataException("Bar has no stock containers");
    var provisions = Enumerable.Range(0, 16).SelectMany(i =>
        ShopFiller.Roll(tavern, bartender, market, data, tables, 1234, 1, i == 0).Units.Select(u => u.Record)).ToHashSet();
    // Regional stock varies. Require a drink and a meal from the existing bar list.
    Check(provisions.Overlaps(["42311-changes_otto.mod", "42310-changes_otto.mod", "1015-gamedata.base"]) &&
        provisions.Overlaps(["1946-gamedata.base", "42334-changes_otto.mod", "43959-rebirth.mod", "43960-rebirth.mod"]) &&
        !provisions.Overlaps(modules) && !provisions.Overlaps(Recovered.Pieces), "Unexpected bar stock");
    Console.WriteLine($"Spare Parts Bar: {tavern.Containers.Count} containers, {bar.Beds} beds, food and drink verified");
    var doctor = SquadTemplate.From(db.Find(LabResidents.Robotics)!);
    var clinic = Shop.ForBuilding(roles[LabResidents.Robotics], trader);
    Check(doctor.HasShop && clinic != null && doctor.Leader?.Id == "64666-rebirth.mod", "Missing robotics merchant");
    var merchandise = Enumerable.Range(0, 16).SelectMany(i =>
        ShopFiller.Roll(clinic!, doctor, market, data, tables, 1234, 1, i == 0).Units.Select(u => u.Record)).ToHashSet();
    Check(merchandise.Contains("18020-gamedata.base") && merchandise.Any(id => db.Find(id)?.Type == FcsRecordType.LimbReplacement),
        "Missing repair kits or prosthetics");
    Console.WriteLine($"Robotics Workshop: {clinic!.Containers.Count} stock containers, repair kits and limbs verified");
    Check(roles[LabTrader].Fixtures.Any(f => f.Function == TownBuildings.ShopFunction && f.HoldsShopStock), "Missing lab counter");
    TestStock(SquadTemplate.From(db.Find(LabTrader)!), Shop.ForBuilding(roles[LabTrader], trader)!);

    var selected = args.FirstOrDefault() == "--labs" ? Labs : Station;
    var levelFolder = Path.Combine(staging.FullName, selected);
    foreach (var (townId, residentId, stockId) in new[] { (Station, Specialist, StationStock), (Labs, LabTrader, LabStock) })
    {
        var town = TownData.From(db.Find(townId)!);
        var name = db.Find(townId)!.Name;
        var owner=townId==Station ? Expedition.Id : Hunters;
        Check(town.Type == TownType.Outpost && town.IsPublic && town.Faction == owner && town.ResidentsOverride, $"Invalid outpost {name}");
        var building = Placement.Verify(args.Length == 2 && selected == townId ? args[1] : null,
            Path.Combine(staging.FullName, townId), db, layouts, townId);
        var resident = ResidentHomes.Assign(db, town, data.Factions[data.FactionIndex(owner)], [building], null).Single().Template;
        Check(resident.Id == residentId && resident.HasShop && resident.Faction == owner &&
            building.ExteriorLayouts.Contains(resident.LayoutExterior) && resident.Vendors.Single().Id == stockId,
            $"Missing {name} trader, sign or stock");
        var furnished = TownBuildings.Relay(db, layouts, building, resident.LayoutInterior, resident.LayoutExterior);
        var shop = Shop.ForBuilding(furnished, townId==Station ? stationTrader : trader);
        // Trading uses the resident and BF_SHOP counter. IsShop is an exterior flag absent on vanilla signs.
        Check(furnished.Fixtures.Any(f => f.Function == TownBuildings.ShopFunction && f.HoldsShopStock)
            && shop != null, $"No counter or stock containers in {name}");
        Console.WriteLine($"{name} resident assigned in {house.Name} at {building.Position}, {shop!.Containers.Count} stock containers");
        TestStock(resident, shop);
    }

    void TestStock(SquadTemplate squad, Shop source)
    {
        var seen = new HashSet<string>();
        var counts = new List<int>();
        var suits = new HashSet<string>();
        var gearSeen=new HashSet<string>();
        bool specialist = squad.Id is Specialist or LabTrader;
        for (int i = 0; i < 128; i++)
        {
            var fill = ShopFiller.Roll(source, squad, market, data, tables, 1234, 1, i == 0);
            var upgrades = fill.Units.Where(u => modules.Contains(u.Record)).ToArray();
            seen.UnionWith(upgrades.Select(u => u.Record));
            counts.Add(upgrades.Length);
            var recovered = fill.Units.Where(u => Recovered.Pieces.Contains(u.Record)).ToList();
            suits.UnionWith(recovered.Select(u => u.Record));
            var newGear=fill.Units.Where(u=>Expedition.Gear.Contains(u.Record)).ToList();
            foreach(var unit in newGear)
            {
                Check(market.UnitPrice(unit,false,stationTrader,expeditionIndex)>0,"Invalid armory price "+unit.Name);
                if(Expedition.Blades.Contains(unit.Record))
                    Check(unit.CompanyId==Expedition.Smith && unit.Level is 55 or 60,"Invalid blade grade "+unit.Level);
            }
            gearSeen.UnionWith(newGear.Select(u=>u.Record));
            Check(specialist ? upgrades.Length + recovered.Count + newGear.Count == fill.Units.Count : upgrades.Length < fill.Units.Count && recovered.Count == 0,
                $"Unexpected stock at {squad.Name}");
        }
        Check(squad.Id==Specialist ? gearSeen.SetEquals(Expedition.Gear) : gearSeen.Count==0,
            $"Stock coverage at {squad.Name}: {string.Join(",",gearSeen)}");
        if(squad.Id==Specialist) Console.WriteLine($"Zeta armory verified {gearSeen.Count} Dorulak items and weapon grades over 128 fills");
        Check(seen.SetEquals(modules) && (specialist ? suits.SetEquals(Recovered.Pieces) : counts.Min() > 0), $"Missing modules at {squad.Name}");
        Console.WriteLine($"{squad.Name}: {counts.Min()}–{counts.Max()} module rolls per fill");
    }

    if (args.Length == 2)
    {
        const string output = "placement/leveldata";
        if (Directory.Exists(output)) throw new IOException("Move the previous placement/leveldata aside first.");
        Directory.CreateDirectory(output);
        foreach (var f in Directory.GetFiles(levelFolder)) File.Copy(f, Path.Combine(output, Path.GetFileName(f)));
        Console.WriteLine($"{db.Find(selected)!.Name} staged in {output}");
    }
    foreach (var file in Directory.GetFiles(addon, "*", SearchOption.AllDirectories).Where(f => f != path))
    {
        var dest = Path.Combine("mod", Name, Path.GetRelativePath(addon, file));
        Directory.CreateDirectory(Path.GetDirectoryName(dest)!);
        File.Copy(file, dest, true);
    }
    Directory.CreateDirectory(Path.GetDirectoryName(target)!);
    File.Copy(path, target, true);
    Console.WriteLine($"PASS {patch.Records.Count} FCS records -> {target}");
}
finally
{
    staging.Delete(true);
}
