---
title: AI Policy
description: "How AI coding tools help build GpgFrontend, the rules for using them, what they are not allowed to do, and how every change is checked before it reaches you."
sidebar:
  label: AI Policy
  order: 10
---

Since spring 2026, AI coding tools have written much of GpgFrontend's code.
This page explains what they do, the rules they work under, and how every change
is checked, so you can judge it for yourself.

## The Short Answer

If you only read one thing, read this table.

| Your question                   | Answer                                  |
| :------------------------------ | :-------------------------------------- |
| Is there AI in the app?         | **No.** There is no AI feature at all.  |
| Is anything I do sent to an AI? | **No.** There is no AI service to use.  |
| Did AI write the encryption?    | **No.** GnuPG and rPGP do it.           |
| Did AI design the app?          | **No.** A person designs it.            |
| Is AI used at all, then?        | **Yes.** It writes much of the code.    |
| Does AI decide what goes in?    | **No.** A person approves every change. |

The sections below explain each answer.

## The Project Came First

GpgFrontend was not made by asking a machine for an app.

Work started in **May 2021**, five years before AI tools joined it. The design
came first, and it came from a person:

| When     | What                           |
| :------- | :----------------------------- |
| **2021** | The core is rewritten.         |
| **2023** | The module system arrives.     |
| **2025** | A full security overhaul.      |
| **2026** | AI coding tools join the work. |

In 2021, the core was thrown away and rewritten from scratch. This is why the
version number jumped to 2. The module system of 2023 lets parts of the app be
built and loaded separately. The security overhaul came in v2.1.9 and changed
how keys are stored, protected in memory, and rotated.

That work came from years of reading and studying, as described in the
maintainer's article ["The Past and Present of
GpgFrontend"][blog-history].

GpgFrontend is also not the biggest system its
[maintainer][blog-about-me] has worked on. Behind it are
years of backend engineering on far larger systems, and graduate study in
cryptography, security and computer systems.

That background includes knowing how these AI models work and where they fail.
They are treated as what they are: fast, tireless, and confident even when they
are wrong.

## What the AI Tools Do

The tools used are AI coding agents. An agent is an AI tool that can read the
source code, make changes and run the tests when it is asked to. It works on a
task that a person describes.

Agents now write most of the new code: features, fixes, tests, interface work
and documentation. They also help track down bugs and look over changes for
mistakes.

The first reason for using them is speed. The maintainer estimates that work now
goes more than five times faster than before.

The more important change is what gets done at all. Two kinds of work used to be
put off:

- **Tests.** Writing them is slow and dull, and it was easy to keep postponing.
  Now there are thousands, of many kinds. Some check small pieces of code or
  single windows. Some run whole tasks from start to finish, the way you
  would. Others repeat the same work many times, watch how memory is used, or
  feed in random, broken input to look for crashes.
- **Interface code.** The repetitive part of building windows, dialogs and
  settings pages. There are dozens of those, most of them built from the same
  patterns over and over.

The tools have also become much better. Early AI code needed so much fixing
that it was hardly worth the trouble. Today, a change is often right on the
first or second try. As the tools improve, the work one person can cover keeps
growing.

That matters, because GpgFrontend is maintained by one person, and its code has
grown to hundreds of thousands of lines. No person can keep all of that in
their head. An agent can keep far more of it in view at once, and follow how a
change in one place affects the others.

Some useful features were wanted for a long time, but there was never the time
or energy to build them. With these tools, they can be built, tested and kept
working. Without them, some of those features would not exist.

There is a second reason. Everyone has these tools now, including people who
look for weaknesses in software and in encryption. A security tool that refuses
them would fall behind the people it has to keep up with. The maintainer's
article ["Only Machines Can Beat Machines"][blog-machines] explains this view
in full.

## The Rules

Whether AI was used does not decide how good a project is. What matters is the
person who stands behind it. Agents write code, but they do not run the
project. These rules say how that works.

### Using AI Tools

1. **A person sets the task.** Every piece of work starts with the maintainer
   deciding what should be done, and why. The tools do not choose their own
   work.
2. **A person makes the decisions.** The design, what to support, when to
   support it, and what to leave out are decided by the maintainer. An agent
   does not always make the right call, so it does not make the calls.
3. **Nothing goes in unread.** Every change is read and understood before it is
   accepted. It is judged against years of feedback from real users, and of odd
   cases found along the way. One agent may check another's work, but the last
   word is always a person's.
4. **People talk to people.** Bug reports and messages are read and answered by
   a person, not handed to an agent to deal with alone.
5. **Writing stays right and safe.** In writing, such as this manual, AI tools
   may draft and edit the text. What they write must be correct and safe to
   follow. Facts are checked against the source code, and nothing made up is
   allowed to stay.
6. **The responsibility stays with a person.** "The AI did it" is never an
   excuse. A mistake in GpgFrontend is the maintainer's mistake.

### Discipline in the Code

1. **Reuse what exists.** New work uses the code and tools already in the
   project, rather than inventing new ones.
2. **Match the code around it.** New code follows the same style, naming and
   structure as the code next to it.
3. **Every change comes with tests.** Tests are added or updated with each
   change, and they must pass.
4. **Grow step by step.** The design changes in small, steady steps, never by a
   big rewrite every few weeks. Tidying up is done along the way, so the
   structure stays clean and problems are fixed while they are small.
5. **The privacy policy stays true.** A change that affects your privacy
   updates the app's privacy policy in the same step.

AI tools can get most of the way to a working program very quickly. The last
part, the part that makes software worth trusting, still takes experience and
care.

## What They Are Not Allowed to Do

These limits do not move, and they are the ones that matter for your safety.

**They do not write the cryptography.** The real work of encrypting, signing and
handling keys is done by **GnuPG** and **rPGP**. Those are long-standing,
independent projects with their own developers, their own review and their own
audits. GpgFrontend asks them to do the job rather than inventing its own.

You can check this yourself, without trusting anybody. The source code contains
no encryption algorithms of its own. For OpenPGP, it calls the GnuPG library
from more than two hundred places, and the rPGP library from the Rust side.
The app's own saved data, profile files and key packages are protected with
the well-known **libsodium** library (XChaCha20-Poly1305 encryption, and
Argon2id to turn a password into a key). There is no home-made cryptography in
it to get wrong, no matter who or what wrote the surrounding code.

**They are not in the app.** Neither GpgFrontend nor any of its modules contains
an AI feature or contacts an AI service. Nothing you type, encrypt, sign or open
is sent anywhere.

**They never see your data.** Development happens on test keys and sample files.
Your keys stay on your computer, so no AI tool has any route to them.

## How Every Change Is Checked

Using AI tools does not lower the bar. Every change clears the same checks:

| Check                      | What it means                            |
| :------------------------- | :--------------------------------------- |
| **A person directed it**   | The maintainer set its goal first.       |
| **It builds**              | It compiles on Windows, macOS and Linux. |
| **It passes the tests**    | Thousands of automated tests pass.       |
| **It still interoperates** | It still works with GnuPG and OpenPGP.   |

A change that does not match its goal is redone. The interoperability tests
check that keys and messages still work with GnuPG and follow the OpenPGP
standard.

Nothing is accepted just because a tool produced it. A change that cannot be
explained does not go in.

:::note[You do not have to take our word for any of this]
Every line of source is public, and every official release is built in the open
by GitHub Actions and then signed. You can check that the copy you downloaded
matches the code it claims to come from. See
[Verify Your Download](/appendix/code-binary-verify/).
:::

## If You Contribute

You are welcome to use AI tools. Two rules apply:

1. **You own what you send.** You must understand every line of your patch and
   be able to explain it. If you cannot, it is not ready.
2. **You must have run it.** Build it and run the tests first. Do not send
   output you have not read and tried.

The same goes for bug reports. Check the problem against the real code and
include the steps to reproduce it. A report based only on an AI guess wastes
time the project does not have.

For everything else, see [Contributing to
GpgFrontend](/appendix/contribute/).

## The Source Code and This Manual

The source code is well commented. Comments explain why the code works the way
it does, not only what it does. If you want to find your way around, an AI
coding assistant pointed at the source code can help you explore it. As with
any tool, check anything important against the code itself.

This manual is a different case. The maintainer's first language is Chinese, and
the manual is written in English, so AI tools help turn rough notes into clear
English. These tools are better at wording than at facts, so every page is read
by a person and its facts are checked against the source code and the release
notes. The maintainer's blog works the same way, as its own
[AI Policy][blog-ai-policy] describes.

Mistakes still get through. If you find one, please report it. Every page has an
"Edit page" link, or you can write to the address on the
[Contact](/overview/contact/) page.

## Why This Page Exists

Plenty of projects use these tools quietly. For an ordinary app, that might not
matter much.

A security tool is different. If you cannot see how something is made, you are
being asked to trust it on faith. This page says plainly what the tools are used
for, what they are kept away from, and how every change is checked. That is a
better basis for trust than silence.

People choose encryption software because they trust it. That trust does not
come from who typed the code. It comes from years of steady work, real users,
source code anyone can read, and a person who answers for the app. Here, that
is the person who has been maintaining it since 2021.

[blog-history]: https://blog.bktus.com/en/archives/u8hywl/
[blog-about-me]: https://blog.bktus.com/en/about-me/
[blog-machines]: https://blog.bktus.com/en/archives/wuoafy/
[blog-ai-policy]: https://blog.bktus.com/en/ai-policy/
