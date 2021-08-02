import asyncio
import datetime
import discord as d
from discord.ext import commands
import json
from discord.ext.commands import bot
import os
import random
import DiscordUtils
import time
from discord.ext.commands import has_permissions, CheckFailure

client = commands.Bot(command_prefix='-', intents=d.Intents.all())
Token = 'ODcxMTQ5ODM2ODM2MTU1NDAy.YQXHgg.DeRGYRbdpnHzuQkVf5lToi0yQv4'
tracker = DiscordUtils.InviteTracker(client)


@client.event
async def on_ready():
    print(f'I am online as {client.user.name}')


@client.event
async def on_member_join(member):
    channel = client.get_channel(862293635588685854)
    inviter = await tracker.fetch_inviter(member)
    await open_account(inviter)
    await open_account(inviter, 'fake')
    await open_account(inviter, 'bonus')
    await open_account(inviter, 'left')

    val = await open_invited(member, 'invited_by', inviter)
    await invited_by_update(member, inviter)
    if time.time() - member.created_at.timestamp() < 86400:
        await open_account(inviter, 'fake')
        await fake_update(inviter, 1)
    elif time.time() - member.created_at.timestamp() > 86400:
        await open_account(inviter)
        await invite_update(inviter, 1)
        await open_account(member, 'invited')
        await invited_by_update(member, inviter)
    type_1 = await invite_update(inviter)
    type_2 = await fake_update(inviter)
    type_3 = await bonus_update(inviter)
    type_4 = await leave_update(inviter)
    em_welcome = f"{member.mention} Welcome To {channel.guild.name}. 👋\n" \
                 f"You Were Invited By {inviter.mention} (`{int(type_1[0]) + int(type_3[0])}` invites)\n" \
                 f"Now We Are At `{channel.guild.member_count}` Members! 😉"
    await channel.send(em_welcome)


@client.event
async def on_member_remove(member):
    remove_from = await invited_by_update(member)
    remove_from = client.get_user(int(remove_from))
    await open_leave_times(member, 'leave_times', remove_from)
    await open_account(remove_from, 'left')
    val = await leave_times_update(member, remove_from)
    await invite_update(remove_from, -1)
    if val[0] == 1:
        await leave_update(remove_from, 1)


@client.command(aliases=['Invites', 'invite'])
async def invites(ctx, member: d.Member = None):
    if member is None:
        member = ctx.author
    await open_account(member)
    await open_account(member, 'fake')
    await open_account(member, 'bonus')
    await open_account(member, 'left')
    type_1 = await invite_update(member)
    type_2 = await fake_update(member)
    type_3 = await bonus_update(member)
    type_4 = await leave_update(member)
    em_invite = d.Embed(
        title=f'__**{member} Invites 📨**__', description=f'**`{member}`'
                                                          f' has {int(type_1[0]) + int(type_3[0])} Invites\n({type_1[0]} Regular | {type_3[0]} Bonus | {type_4[0]} Leaves | {type_2[0]} '
                                                          f'Fakes)**',
        colour=d.Colour.dark_gold()
    )
    await ctx.send(embed=em_invite)


async def invite_update(user, change=0, mode='invites'):
    with open(f'invites.json', 'r') as f:
        invites_mode = json.load(f)
    invites_mode[str(user.id)][mode] += change
    with open(f'{mode}.json', 'w') as f:
        json.dump(invites_mode, f)
    bal = [invites_mode[str(user.id)]['invites']]
    return bal


async def fake_update(user, change=0, mode='fake'):
    with open(f'fake.json', 'r') as f:
        invites_mode = json.load(f)
    invites_mode[str(user.id)][mode] += change
    with open(f'{mode}.json', 'w') as f:
        json.dump(invites_mode, f)
    bal = [invites_mode[str(user.id)]['fake']]
    return bal


async def bonus_update(user, change=0, mode='bonus'):
    with open(f'bonus.json', 'r') as f:
        invites_mode = json.load(f)
    invites_mode[str(user.id)][mode] += change
    with open(f'{mode}.json', 'w') as f:
        json.dump(invites_mode, f)
    bal = [invites_mode[str(user.id)]['bonus']]
    return bal


async def leave_update(user, change=0, mode='left'):
    with open(f'left.json', 'r') as f:
        invites_mode = json.load(f)
    invites_mode[str(user.id)][mode] += change
    with open(f'{mode}.json', 'w') as f:
        json.dump(invites_mode, f)
    bal = [invites_mode[str(user.id)]['left']]
    return bal


async def open_account(user, mode='invites'):
    with open(f'{mode}.json', 'r') as f:
        users = json.load(f)
    if str(user.id) in users:
        return False
    else:
        users[str(user.id)] = {}
        if mode != 'invited_by':
            users[str(user.id)][f'{mode}'] = 0
    with open(f'{mode}.json', 'w') as f:
        json.dump(users, f)
    return users


async def open_invited(user, mode='invited_by', inviter=None):
    with open(f'{mode}.json', 'r') as f:
        users = json.load(f)
    try:
        print(users[str(user.id)][f'{mode}'])
    except:
        users[str(user.id)] = {}
        users[str(user.id)][f'{mode}'] = None
    if str(user.id) in users and inviter.id == users[str(user.id)][f'{mode}']:
        return False
    elif inviter.id != users[str(user.id)][f'{mode}']:
        users[str(user.id)][f'{mode}'] = inviter.id
    with open(f'{mode}.json', 'w') as f:
        json.dump(users, f)
    return True


async def invited_by_update(user, inviter=None, mode='invited_by'):
    with open(f'invited_by.json', 'r') as f:
        invites_mode = json.load(f)
    if inviter is not None:
        invites_mode[str(user.id)][mode] = inviter.id
    with open(f'{mode}.json', 'w') as f:
        json.dump(invites_mode, f)
    bal = invites_mode[str(user.id)]['invited_by']
    return bal


async def open_leave_times(user, mode='leave_times', inviter=None):
    with open(f'{mode}.json', 'r') as f:
        users = json.load(f)
    if str(user.id) + str(inviter.id) in users:
        return False
    else:
        users[str(user.id) + str(inviter.id)] = {}
        times_left = 0
        users[str(user.id) + str(inviter.id)][mode] = times_left
    with open(f'{mode}.json', 'w') as f:
        json.dump(users, f)
    return True


async def leave_times_update(user, inviter=None, mode='leave_times', amount=1):
    with open(f'leave_times.json', 'r') as f:
        invites_mode = json.load(f)
    if inviter is not None:
        invites_mode[str(user.id) + str(inviter.id)][mode] += amount
    with open(f'{mode}.json', 'w') as f:
        json.dump(invites_mode, f)
    bal = [invites_mode[str(user.id) + str(inviter.id)][mode]]
    return bal


@client.command(aliases=['addinvites'])
@has_permissions(administrator=True)
async def add(ctx, member: d.Member = None, amount=None):
    if member is None:
        member = ctx.author
    await open_account(member)
    await open_account(member, 'fake')
    await open_account(member, 'bonus')
    await open_account(member, 'left')
    type_3 = await bonus_update(member)
    if amount is None:
        await ctx.send(f'**Please enter the amount of the invites you want to add {member.name}.**')
        return

    try:
        amount = int(amount)
    except:
        await ctx.send('**The amount must be an integer!**')
        return
    if amount < 0:
        await ctx.send('**The amount must be positive!**')
        return
    elif amount == 0:
        await ctx.send('**The amount must be bigger than zero.**')
        return
    await bonus_update(member, amount)
    with open('bonus.json', 'r') as f:
        users = json.load(f)
    bonus_amt = users[str(member.id)]['bonus']
    if amount > 1:
        success_embed = d.Embed(
            title='__**Success**__', description=f'**{amount} invites were added to {member.mention}.**'
        )
        await ctx.send(embed=success_embed)
    elif amount == 1:
        success_embed = d.Embed(
            title='__**Success**__', description=f'**{amount} invite was added to {member.mention}.**'
        )
        await ctx.send(embed=success_embed)


@client.command(aliases=['removeinvites'])
@has_permissions(administrator=True)
async def remove(ctx, member: d.Member = None, amount=None):
    if member is None:
        member = ctx.author
    await open_account(member)
    await open_account(member, 'fake')
    await open_account(member, 'bonus')
    await open_account(member, 'left')
    type_3 = await invite_update(member)
    if amount is None:
        await ctx.send(f'**Please enter the amount of the invites you want to remove from {member.name}.**')
        return

    try:
        amount = int(amount)
    except:
        await ctx.send('**The amount must be an integer!**')
        return
    if amount < 0:
        await ctx.send('**The amount must be positive!**')
        return
    elif amount == 0:
        await ctx.send('**The amount must be bigger than zero.**')
        return
    await invite_update(member, -1 * amount)
    with open('bonus.json', 'r') as f:
        users = json.load(f)
    bonus_amt = users[str(member.id)]['bonus']
    if amount > 1:
        success_embed = d.Embed(
            title='__**Success**__', description=f'**{amount} invites were removed from {member.mention}.**'
        )
        await ctx.send(embed=success_embed)
    elif amount == 1:
        success_embed = d.Embed(
            title='__**Success**__', description=f'**{amount} invite was removed from {member.mention}.**'
        )
        await ctx.send(embed=success_embed)


@client.command(aliases=['resetinvites'])
@has_permissions(administrator=True)
async def reset(ctx, member: d.Member = None):
    if member is None:
        member = ctx.author
    await open_account(member)
    await open_account(member, 'fake')
    await open_account(member, 'bonus')
    await open_account(member, 'left')
    type_1 = await bonus_update(member)
    type_2 = await fake_update(member)
    type_3 = await invite_update(member)
    type_4 = await leave_update(member)
    await invite_update(member, -1 * int(type_3[0]))
    await fake_update(member, -1 * int(type_2[0]))
    await leave_update(member, -1 * int(type_4[0]))
    await bonus_update(member, -1 * int(type_1[0]))
    with open('bonus.json', 'r') as f:
        users = json.load(f)
    bonus_amt = users[str(member.id)]['bonus']
    success_embed = d.Embed(
        title='__**Success**__', description=f'**The invites of {member.mention} were resetted.**'
    )
    await ctx.send(embed=success_embed)


@client.command()
@commands.cooldown(1, 5, commands.BucketType.user)
async def top(ctx, x=10):
    with open('invites.json', 'r') as f:
        users = json.load(f)
    with open('bonus.json', 'r') as f:
        users_2 = json.load(f)
    leaderboard = {}
    total = []
    names = []
    a = 1
    e = 0
    for user in users:
        name = user
        print(name)
        name = int(user)
        total_amount = e
        total_amount += int(users[user]['invites']) + int(users_2[user]['bonus'])
        print(total_amount)
        leaderboard[total_amount] = name
        total.append(total_amount)
        e += -1
    total = sorted(total, reverse=True)
    print(names)
    em_top = d.Embed(
        title=f"__**Top {x} Members With The Most Invites**__", colour=d.Colour.blue()
    )
    e = 0
    inx = 1
    for amt in total:
        id_ = leaderboard[amt]
        print(id_)
        member = await client.fetch_user(id_)
        print(member)
        type_1 = await invite_update(member)
        type_2 = await leave_update(member)
        type_3 = await fake_update(member)
        type_4 = await bonus_update(member)
        name = member.name
        em_top.add_field(name=f'{inx}. {name}:',
                         value=f'{amt + e} Invites in total. ({type_1[0]} Regular | {type_4[0]} Bonus | {type_2[0]} Leaves | {type_3[0]} Fakes)',
                         inline=False)
        if inx == x:
            break
        else:
            inx += 1
            e += 1
    await ctx.send(embed=em_top)


client.remove_command('help')


@client.command()
async def help(ctx):
    help_embd = d.Embed(
        title='__**Invite Commands**__', description='Syntax:\n'
                                                     '**[] = Required**\n'
                                                     '**<> = Optional**\n'
                                                     '**-invites <member>:** Shows how much invites the member has.\n'
                                                     '**-top <x>:** Shows the top x members with the most invites\n'
                                                     '**-remove <member> [amount]:** Deletes a specified amount of '
                                                     'invites to a member.\n '
                                                     '**-add <member> [amount]:** Deletes a specified amount of '
                                                     'invites to a member.\n '
    )
    await ctx.send(embed=help_embd)


client.run(Token)
