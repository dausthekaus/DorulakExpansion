using Meitou.Data;
using Meitou.Data.Characters;
using Meitou.Data.Fcs;
using Meitou.Data.Gameplay.Dialogue;
using static Meitou.Data.Fcs.FcsRecordType;

static class Captain
{
    public const string Maria="61-DorulakExpansion.mod", WatchAI="62-DorulakExpansion.mod";
    const string Race="17-gamedata.quack", Ponytail="2649-clothes_v2.mod";
    const string Body="./mods/DorulakExpansion/Characters/Maria.bod2";
    static string Id(int n)=>Recovered.Id(n);

    public static void WriteBody(GameDatabase db,string root,string sandbox)
    {
        var look=CharacterGenerator.Generate(db,root,db.Find(Race)!,2419,true).Appearance.Record;
        look.Id=1; look.StringId="1--INGAME"; look.Flags=0; look.Name="Captain Maria";
        look.Strings["hair style"]=Ponytail;
        look.Floats["Hair Colour"]=12;
        look.Floats["Hair Saturation"]=40;
        look.Floats["Hair Brightness"]=94;
        var path=Path.Combine(sandbox,Body);
        Directory.CreateDirectory(Path.GetDirectoryName(path)!);
        FcsWriter.WriteFile(new FcsFile {FileType=FcsFileType.V15,NextId=1,Records={look}},path);
    }
    public static void Add(FcsFile file,GameDatabase db)
    {
        var captain=new FcsRecord
        {
            StringId=Maria,Name="Captain Maria",RecordType=Character,Flags=0x12,
            Bools={["unique"]=true,["named"]=false},
            Ints={["female chance"]=100,["armour grade"]=3,["combat stats"]=55,["strength"]=50,["NPC class"]=9},
            Floats={["faction importance"]=1},
            Filenames={["body"]=Body},
            References={
                ["race"]=[new(Race,100,0,0)],["faction"]=[new(Expedition.Id,0,0,0)],
                ["clothing"]=StationArmor.Recon.Select(p=>new FcsReference(p,1,100,0)).ToList(),
                ["weapons"]=[new("58-Dorulak.mod",1,0,100)],["weapon level"]=[new(Expedition.Smith,100,0,0)],
                ["dialogue"]=[new(Id(63),0,100,0)]
            }
        };
        file.Records.Add(captain);
        // Give the leader the tower guard post. Squad members retain the town patrol.
        List<FcsReference> Goals(string source)=>db.Find(source)!.GetReferences("Leader AI Goals")
            .Select(r=>new FcsReference(r.TargetStringId,r.Values.Value0,r.Values.Value1,r.Values.Value2)).ToList();
        file.Records.Add(new FcsRecord
        {
            StringId=WatchAI,Name="Dharian tower command and patrol",RecordType=AiPackage,Flags=0x12,
            References={["Leader AI Goals"]=Goals("51815-rebirth.mod"),["Squad AI Goals"]=Goals("65865-rebirth.mod")}
        });
        void Say(int n,string text,int speaker,params int[] children)
        {
            var line=new FcsRecord
            {
                StringId=Id(n),Name="Maria - "+n,RecordType=n==63?Dialogue:DialogueLine,Flags=0x12,
                Ints={["speaker"]=speaker,["repetition limit"]=0},
                Floats={["chance permanent"]=100,["chance temporary"]=100}
            };
            if(n==63)line.Bools["monologue"]=true;
            else line.Strings["text0"]=text;
            if(children.Length>0)line.References["lines"]=children.Select(i=>new FcsReference(Id(i),children.Length==1?100:0,0,0)).ToList();
            file.Records.Add(line);
        }
        Say(63,"",0,64);
        Say(64,"Mind the survey sheets. One gust off that balcony and we're walking the desert all over again. Captain Maria, Dharian Expedition. What do you need?",0,65,67,69,71,73,75,77);
        Say(65,"Where did you people come from?",2,66);
        Say(66,"A country a long way from here. Its name stays with the crew. See that little Z on the map? That's where our charts start. The route we took to get here stays off the page.",0);
        Say(67,"What are you researching?",2,68);
        Say(68,"Old power units. We've pulled three from the sand this month. Two were dead. The third was still warm. I'd like to know what kept it running all those years.",0);
        Say(69,"Whose side are you on?",2,70);
        Say(70,"We try to keep out of local politics. Every lord who asks for a copy of my maps wants to know which passes will take an army. So far, they've all gone home empty-handed.",0);
        Say(71,"What do you make of the Holy Nation?",2,72);
        Say(72,"One of my scouts wears a metal leg. A paladin took one look at it and called her a servant of darkness. She lost that leg digging two men out of a cave-in.",0);
        Say(73,"And the United Cities?",2,74);
        Say(74,"I watched a man get dragged off in irons for being too poor to eat. The noble who owned the slave camp was selling grain across the street. Tell me how that's justice.",0);
        Say(75,"Would you work with the Shek Kingdom?",2,76);
        Say(76,"Their war leaders are too barbaric to work with. I asked one how he'd get a wounded surveyor out of a ruin. He asked why I'd want to. That was a short meeting.",0);
        Say(77,"I'll leave you to your maps, Captain.",2,78);
        Say(78,"Safe travels. And pull that door shut behind you, will you?",0);
    }
    public static void Verify(GameDatabase db,string sandbox)
    {
        var npc=db.Find(Maria)!;
        var kit=CharacterGenerator.Generate(db,sandbox,npc,42);
        var greeting=new DialogueDatabase(db).SetFor(Maria,StationResidents.Watch,true,false,false)
            .For(DialogueEvents.PlayerTalkToMe).Single().Children.Single();
        if(!npc.GetBool("unique") || npc.GetBool("named") || kit.Generated || kit.Race.StringId!=Race || !kit.Female ||
           kit.Appearance.HairId!=Ponytail || kit.Appearance.Get("Hair Brightness")!=94 || kit.Appearance.HeadId==null ||
           !kit.Clothing.Select(x=>x.Record.StringId).ToHashSet().SetEquals(StationArmor.Recon) ||
           greeting.Speaker!=Talker.Me || greeting.Children.Count!=7 ||
           greeting.Children.Any(c=>c.Speaker!=Talker.TargetIfPlayer || c.Texts.Count!=1 ||
             c.Children.Single().Speaker!=Talker.Me || c.Children.Single().Texts.Count!=1))
            throw new InvalidDataException("Maria appearance, suit or dialogue failed");
        Console.WriteLine("Captain Maria: unique female Greenlander, blonde ponytail, DHN-Y, seven conversation choices");
    }
}
