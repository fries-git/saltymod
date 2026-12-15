from sltfluxpy import *
import os
from dotenv import load_dotenv
import expletives as ex
from profanex import *
import wikipedia

load_dotenv()

slurconfig = slurconfig = FilterConfig(normalize_repeated_chars=True,normalize_separated_runs=True,enable_fuzzy=True,threshold=60,categories=frozenset([Category.SLURS]))
slurfilter = Filter(slurconfig)

normconfig = FilterConfig(normalize_repeated_chars=True,normalize_separated_runs=True)
normfilter = Filter(normconfig)

doadvancedlogging(True)
config.setbottoken(os.getenv("BOTTOKEN"))
logchannel = os.getenv("LOG")

async def connect():
    async for data in gateway.gatewayconnect(generateguildlist()):
        event = data.get("t")
        payload = data.get("d")

        if event == "MESSAGE_CREATE":
            content = payload["content"]
            if content:
                author_id = payload["author"]["id"]
                channel_id = payload["channel_id"]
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
                except Exception as e:
                    print(str(e))

        if event == "MESSAGE_DELETE":
            try:
                content = payload["content"]
                if content == None:
                    content = "Image attached was not saved."
                
                if normfilter.contains(content):
                    channel_id = payload["channel_id"]
                    author_id = payload["author_id"]
                    embed = embedsimple("explicit message log", f"Message Deleted: <@{author_id}> - {content}", 16711680, f"In <#{channel_id}>")
                    sendembed(logchannel, embed)

            except Exception:
                print("error")

if __name__ == "__main__":
    asyncio.run(connect())