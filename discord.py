
from sltfluxpy import *
import os
from dotenv import load_dotenv
import expletives as ex
from profanex import *
import wikipedia
from tinydb import TinyDB, Query

channelsdb = TinyDB("discorddb.json")
channel = Query()

load_dotenv()

slurconfig = slurconfig = FilterConfig(normalize_repeated_chars=True,normalize_separated_runs=True,enable_fuzzy=True,threshold=80,categories=frozenset([Category.SLURS]))
slurfilter = Filter(slurconfig)

normconfig = FilterConfig(normalize_repeated_chars=True,normalize_separated_runs=True)
normfilter = Filter(normconfig)

doadvancedlogging(True)
config.setbottoken(os.getenv("DISCORDBOT"))
discordapi()

selfid = getcurrentuser()["id"]
print(f"I am {selfid}")

def getlogchannel(guild_id):
    data = channelsdb.get(Query().guild_id == str(guild_id))
    return data["channel_id"] if data else None

async def connect():
    async for data in gateway.discordgatewayconnect(intents = "all"):
        
        event = data.get("t")
        payload = data.get("d")

        if event == "MESSAGE_CREATE":
            print("MESSAGE")
            content = payload["content"]
            if content:
                author_id = payload["author"]["id"]
                channel_id = payload["channel_id"]
                if author_id != selfid:
                    try:
                        guild_id = payload["guild_id"]

                        if slurfilter.contains(content):
                            message_id = payload["id"]
                            deletemessage(channel_id, message_id)
                            sendmessage(channel_id, f"Woah! Mind your language <@{author_id}>")
                            print(timeoutmember(guild_id, author_id, 24, f"Usage of slur: {content}"))
                            id = startdm(author_id)
                            sendmessage(id, f"You were timed out for 24 hours in ***{guildname(guild_id)}*** for: {content}\nIf you believe this to be a mistake please get in contact with the server owners.")
                        
                        elif content == "!wiki":
                            try:
                                print("Wiki!")
                                page = wikipedia.random(pages=1)
                                article = wikipedia.page(page)

                                embed = embedsimple(article.title, article.content, 65280, f"<@{author_id}>")
                                sendembed(channel_id, embed)
                            except Exception as e:
                                sendmessage(channel_id, e)

                        elif content == "!guh":
                            try:
                                sendmessage(channel_id, "guh")
                            except:
                                pass

                        elif content.split(maxsplit=1)[0] == "!setlog":
                            try:
                                channel = content.split(maxsplit=1)[1]
                            except Exception:
                                embed = embedsimple("Logging Channel", "Command Failed", 16711680, None)
                                sendembed(channel_id, embed)
                            if guildownerid(guild_id) == author_id:
                                if getchanneldata(channel) != {'code': 'UNKNOWN_CHANNEL', 'message': "Channel wasn't found."}:
                                    embed = embedsimple("Logging Channel", f"Logging channel set to <#{channel}>", 65280, None)
                                    sendembed(channel_id, embed)
                                    channelsdb.upsert({"guild_id": guild_id, "channel_id": channel}, Query().guild_id == guild_id)
                                else:
                                    embed = embedsimple("Logging Channel", f"Channel does not exist", 16711680, None)
                                    sendembed(channel_id, embed)

                            else:
                                embed = embedsimple("Logging Channel", f"You are not guild owner", 16711680, None)
                                sendembed(channel_id, embed)

                        elif "teamwork" in content:
                            print("Makes the dream work.")
                            message_id = payload["id"]
                            react(channel_id, message_id, "🥹")

                    except Exception as e:
                        print(str(e))

        elif event == "MESSAGE_DELETE":
            try:
                guild_id = payload["guild_id"]
                content = payload["content"]

                if content == None:
                    content = "Image attached was not saved."
                
                if normfilter.contains(content):
                    channel_id = payload["channel_id"]
                    author_id = payload["author_id"]
                    embed = embedsimple("explicit message log", f"Message Deleted: <@{author_id}> - {content}", 16711680, f"In <#{channel_id}>")
                    if getlogchannel(guild_id):
                        sendembed(getlogchannel(guild_id), embed)
                    else:
                        sendmessage(channel_id, f"<@{guildownerid(guild_id)}> You have not yet setup a log channel. Set one up with ```!setlog <channelid>```")

            except Exception:
                print("error")

        elif event == "MESSAGE_REACTION_ADD":
            print("reaction added")
            try:
                message_id = payload["message_id"]
                channel_id = payload["channel_id"]
                guild_id = payload["guild_id"]
                reactions = getmessage(channel_id, message_id)["reactions"]

                emoji = quote("⭐", safe="")

                count = next((r["count"] for r in reactions if r["emoji"]["name"] == "⭐"), 0)

                if selfid in [u["id"] for u in requests.get(f"{config.api}/channels/{channel_id}/messages/{message_id}/reactions/{emoji}", headers={"Authorization": config.authorization}).json()]:
                    return
                
                if count >= 3:
                    forwardmessage(1582948144298066053, guild_id, channel_id, message_id)
                    replytomessage(channel_id, "Starboarded!", message_id)
                    react(channel_id, message_id, "⭐")
                                                   
            except Exception as e:
                print(str(e))

        else:
            pass

if __name__ == "__main__":
    asyncio.run(connect())