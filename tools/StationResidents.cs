using Meitou.Data.Fcs;
using static Expansion;

static class StationResidents
{
    public const string Watch="47-DorulakExpansion.mod", Crew="48-DorulakExpansion.mod",
        Gate="49-DorulakExpansion.mod", Lodging="50-DorulakExpansion.mod";
    public const string Bar="51-DorulakExpansion.mod";
    public const string WatchLayout="DHN Watch Room";
    public static void Add(FcsFile file, FcsRecord town)
    {
        var bar=Home(Bar,"Spare Parts Bar",LabResidents.OutpostIII,"Bar",5,3,"3108-gamedata.base");
        LabResidents.ConfigureBar(bar,StationArmor.Bartender,StationArmor.Guard);
        Home(Expedition.Power,"Power Station",LabResidents.Shack,"Power Station",4,6,null);
        town.References["bar squads"]=[new("44859-rebirth.mod",1,100,0)];

        FcsRecord Home(string id,string name,string building,string layout,int priority,int designation,string? ai)
        {
            var record=new FcsRecord
            {
                StringId=id,Name="DHN Outpost Zeta - "+name,RecordType=FcsRecordType.SquadTemplate,Flags=0x12,
                Strings={ ["building name"]=name,["layout interior"]=layout },
                Ints={ ["building designation"]=designation },
                Bools={ ["dont multiply"]=true,["public day"]=true,["public night"]=id==Watch },
                References={
                    ["building"]=[new(building,0,0,0)],["faction"]=[new(Expedition.Id,0,0,0)]
                }
            };
            if(ai!=null) record.References["AI packages"]=[new(ai,0,0,0)];
            file.Records.Add(record);
            town.References["residents"].Add(new(id,1,priority,0));
            return record;
        }
        var watch=Home(Watch,"Station Watch",Stationhouse.Tower,WatchLayout,4,2,Captain.WatchAI);
        watch.References["leader"]=[new(Captain.Maria,1,100,0)];
        watch.References["squad"]=[new(StationArmor.Guard,2,2,0)];
        var workshop=Home(Crew,"Power Armor Workshop",Stationhouse.Hall,"DHN Workshop",4,6,"50393-rebirth.mod");
        workshop.References["squad"]=[new(StationArmor.Guard,1,1,0)];
        workshop.References["squad2"]=[new(StationArmor.Machinist,2,2,0)];
        var guard=Home(Gate,"Gatehouse Quarters",DhnPost.Id,"Residential Small",3,2,"5216-gamedata.base");
        guard.References["squad"]=[new(StationArmor.Gate,2,2,0)];
        var quarters=Home(Lodging,"Survey Crew Quarters",DhnPost.Id,"Residential Small",2,0,"50354-rebirth.mod");
        quarters.References["squad"]=[new(StationArmor.Scout,2,2,0)];
    }
}
