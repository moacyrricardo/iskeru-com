---
title: "Trying with LLMs is the first step to shipping"
slug: trying-with-llms
lang: en
date: 2026-12-23
author: Moacyr Ricardo
tags: [claude code, antigravity, hardware, mifi, prototype, rich-html, product]
reading_time: ~6 min
summary: "I tried to enable one option on a 4G modem and ended up with new features; I asked for a charger manual and ended up fixing it."
cover: poster-produto-bao.png
translated_by: Claude
---

# Trying with LLMs is the first step to shipping

**TL;DR:** I tried to enable one option on a 4G modem and ended up with a revamp and new features. The EV charger went the same way: I asked for a disassembly manual and ended up fixing it.

![Poster on a wall reading Produto bão é produto NO AR](poster-produto-bao.png) ![Poster on a wall reading Do. There is NO try., with or do not crossed out and Master Yoda drawn beside it](poster-there-is-no-try.png)

They say Santos Dumont used to say it: "produto bão é produto no ar", roughly "a good product is a product in the air" (in Portuguese "no ar" means both "live" and "airborne", which suits the man who flew the 14-bis). I don't know if it's true, but the line hung on the wall of QuintoAndar's second office, and whoever put it there ([André](https://www.linkedin.com/in/andrepenha/), [Péricles](https://www.linkedin.com/in/periclesgumerato/), [Diego](https://www.linkedin.com/in/diequeiroz/)) gave it a prominent place in how I work. It's not a new philosophy: good old Mark Zuckerberg was already saying "Done is better than perfect". But to get to done, you need to *try*.

On the other wall there was this one from "Master Fyoda" (I'm pretty sure it was Péricles's): "Do or do not. There is NO try.". Back then, around 2014, the idea was to commit to solving the messes in front of us; today I think what matters more is getting things started. LLMs get you to the result once you get the question right. And sometimes you really don't know the question: so throwing it away and trying again can be a way to find it. So just do it, just try. Or, if you're a Nike fan, the good old *just do it*. With the right tools, you can keep iterating and watch the question take shape before your eyes. What worked for me was prototyping and organizing things into reports: grab a seat, here comes the story.

There were two situations, not at the same time and with different goals:

- **A 4G modem gathering dust**, one of those pocket 4G routers with a battery. I used it as a portable network with the SIM taken out of my phone (at my kids' parties, for example, it's what keeps the Google Nest speakers playing), but its interface looked like 2012, with no control at all over who connects, and in the US it wouldn't get 4G. It has its own battery.
- **The wall charger for the electric car**, 7.4 kW, 32 A, whose cord got yanked and which stopped working.

In both, I started the same way: a direct prompt without much ambition, still not knowing what I'd do with whatever came back.

## Draft: a plan or a screen

The first step was never a detailed plan. It was a concrete draft, made by the AI, that I could hold in my hands: either a screen or a manual.

**On the MiFi, a screen.** Before touching anything on the device, I took the original interface's files and asked: "use /prototype:mockup to improve its look and feel and ux". [/prototype:mockup](https://moacyrricardo.github.io/skills/prototype-guide.html) is a skill I use for this: it clones the real screen and applies only the change, in a clickable HTML page. Instead of discussing what the new interface should be, I had it to click, get wrong and adjust. Three weeks later, when I asked whether the MiFi could become a Wi-Fi repeater, one of the first steps was again a mockup, which ended up as the "source of truth" for the screens in the spec.

**On the charger, a manual.** I took some photos and opened a session in Antigravity (Google's agent): "help me find disassemble instructions and build me a fix manual using /rich-html:report". [/rich-html:report](https://moacyrricardo.github.io/skills/rich-html-guide.html) is another skill of mine: it pulls the sources together and builds an HTML document with the conclusion on top and the evidence one click below.

![The charger closed, with the cord slipped out of its entry and the colored wires exposed after the yank](carregador-cabo-puxado.jpg)

And the first manual was wrong. Built only from outside photos, it blamed a missing nut at the cable entry. But it did its job as a draft: it told me how to open the unit, and gave me the warning every serious manual gives, to switch off the breaker and measure 0 V before touching anything. It also made some visual guides (something my skill asks for) to show what it thought might have happened to the cables.

## Test: photos, scripts and even an APK

The draft didn't need to be right. It needed to get me testing.

**On the charger, testing meant opening it up and taking photos.** With the panel open, new photos showed the real problem: the wires had been ripped out of the terminal block. One of them, the brown one, was a bit chewed (that one I insulated without even asking AGY; we don't need them for everything, lol). Those new photos produced the second manual, and this one was right:

- which wire goes to which terminal, with the warning that earth goes in the **middle**, not at the end (easy to swap);
- what the blue ring the wires pass through is: a residual-current sensor, which cuts everything if it detects leakage to earth.

**On the MiFi, testing meant probing the Android.** To begin with, I couldn't even get in: to my computer it was an empty USB drive. A hidden page from the vendor itself switched ADB on, and we found out it's essentially an Android 4.4 phone without a screen, rooted out of the box. From there, every question became a script:

- **4G in the US:** a Qualcomm diagnostic client, written on the spot, read the band configuration: of the bands the radio supports, only one is used in Trump-land. It's hardware, there's no fixing it, and that became clear very quickly (my initial hypothesis was that I could extend or customize the app to allow roaming).
- **The new interface vanished at the first reboot.** The vendor app rewrote the original interface on every boot.
- **SMS:** the vendor had switched it off, and the modem received messages and threw them away. It took five tries to learn that Android 4.4 only delivers SMS to an installed app. So we built a 4.8 KB APK.
- **Repeater:** two days of testing on the device, with a kernel crash, Android restarting the hotspot on its own, and a twist: the vendor app, which back in November we had ruled out modifying, is signed with Android's public test key.

## Live: repair and "deploy"

**The charger:** I fixed it myself, with a power screwdriver and electrical tape: luckily, the yank had only disconnected the terminals. Here "live", or the delivery, started with asking whether a disassembly manual was even possible: I assumed I'd need to solder something and wanted the schematics. Asking for the manual, taking photos, asking for a diagnosis and putting all of it into a self-contained HTML file I could open in a garage with no internet (plus the damage being minimal) is what let me deliver the "charger in the air".

![Inside the charger: the wires ripped out of the terminal block, with their ferrules hanging loose](carregador-fios-arrancados.jpg) ![After the repair: the three wires back in the terminal block, with earth in the middle](carregador-religado.jpg)

**The MiFi:** the deploy became a boot hook plus a small server next to the original one, so the interface would survive a reboot. With it live, the next wish showed up: seeing who's connected. That became per-device control (kick someone off, a block list, an allow list), then SMS, then a real battery page. None of this was in the plan, mostly because there was no plan: each live version showed the next one. By the end of the night, [mifi-forge](https://github.com/moacyrricardo/mifi-forge) had two releases.

![The MiFi's original interface on a phone: a 2012 desktop page, tiny on the screen](mifi-antes.png) ![The new mifi-forge interface on a phone: an overview with connection, data usage and Wi-Fi](mifi-depois.png)

*(screenshots with demo data)*

And the repeater? A phone has already browsed over the upstream Wi-Fi without using 4G. It's slow (under 1.5 Mbps where I tested, which is fine by me) and it still drops now and then, so it's [in an open PR](https://github.com/moacyrricardo/mifi-forge/pull/1). It isn't live yet. But it has already flown.

## There is try

In both cases I didn't know the question when I started. I thought it was roaming; it was hardware. I thought it was soldering; it was a loose terminal. It was by trying, and getting it wrong, that the question showed up, and then the AI did the rest.

Sorry, Master Fyoda: *there is try*.

If you have a device sitting around: just try.
