# StarterExtras: hand-written extras for the five starter articles (class version, how sure, words, a listening text,
# four experiments). NOTHING here is public by itself: Extras.ensure_starter_extras() puts them in the review queue as
# "waiting for a Lab Director", and each piece stays invisible to readers until a Lab Director approves it.
#
# Facts were checked on 2026-12-26 against:
#   wombats       the full paper (Soft Matter 2021, copy on the authors' lab site) : 3 wombats, last 17 %, dough test
#   dogs          both full papers (PNAS 2019 and PLoS ONE 2013, open access)
#   bumblebees    the full paper (Animal Behaviour 2022, open access, copy on the authors' lab site)
#   rats          the abstract only (Science 2016 is behind a paywall)
#   water bears   the paper could not be opened; two detailed reports of it (ScienceDaily/University release, National
#                 Geographic), so no numbers of animals are given
# The key is the article's title in Starters.STARTERS.

WOMBAT = "Why wombat poop comes out in cubes"
DOG = "Dogs grew a special muscle for puppy-dog eyes"
BEAR = "Water bears went to space and lived"
RAT = "Rats giggle when tickled, and their brains show it"
BEE = "Bumblebees roll tiny balls just for fun"

EXTRAS: dict = {}

# ---------------------------------------------------------------------------------------------------- wombats
EXTRAS[WOMBAT] = dict(
    sure=dict(
        size="3 wombats", replication="one",
        change_minds="If other teams looked at more wombats and found guts with no stiff and soft parts, or if an even "
                     "gut could make corners too, this explanation would be in trouble."),
    words=[
        ("intestine", "The long, soft tube that food travels through after the stomach. Another word for it is gut."),
        ("gut", "The long tube inside the body that food travels through."),
        ("Ig Nobel Prize", "A real prize with a sense of humour, for research that makes people laugh first and then think."),
        ("moulds", "Hollow shapes. You press or pour something in, and it takes the same shape, like jelly."),
        ("droppings", "A polite word for animal poop."),
    ],
    easy="""Wombats are furry animals from Australia. They dig burrows and eat grass. And they do something very odd: their poop comes out in cubes.

How can a soft, round tube make a shape with corners? A team of scientists wanted to know. They studied the guts of three wombats that had been badly hurt by cars and that vets could not save. The gut is the long tube that food travels through.

The team found that the wall of the gut is not the same all the way round. Some parts are stiff. Some parts are soft. The gut squeezes the poop again and again. The stiff parts move fast. The soft parts move slowly. Bit by bit, that makes corners.

The poop is quite dry at the end, and that may help it keep its shape.

But why cubes? Wombats leave their poop on rocks and logs. Maybe cubes don't roll away. It is a good idea, but nobody has proved it yet.""",
    standard="""A bare-nosed wombat leaves 80 to 100 droppings a day, and they are shaped like cubes. The way out is not square: a scan of a living wombat showed a normal, round opening. So where do the corners come from?

Patricia Yang, David Hu and their team studied the intestines of three wombats that had been hit by cars in Australia and put to sleep by vets. The cubes were already there inside the body. They formed in the last 17 percent of the intestine, where the droppings had become much drier.

The wall of the intestine turned out to be uneven. Some regions were about twice as thick and four times as stiff as others. The team made a computer model of a ring with stiff and soft parts, and let it squeeze over and over. The stiff parts pulled in faster, the middle of the soft parts moved more slowly, and corners appeared.

Why would a wombat need cubes? Wombats leave droppings on rocks and logs, probably as messages. Many people think cubes stay put better. The team tried it with dough. On a gentle slope, dough cubes ended up about 20 centimetres closer to where they landed than dough balls did. On flat ground, the cubes travelled farther! So "cubes don't roll away" is a promising idea, not a proven one.""",
    questions=[
        ("Where do the corners form: inside the wombat's body, or on the way out?",
         "Inside the body, in the last 17 percent of the intestine. The opening itself is round."),
        ("What is special about the wall of a wombat's intestine?",
         "It is uneven. Some parts are thicker and stiffer, and others are softer."),
        ("What did the team use a computer model for?",
         "To test their idea: they let a ring with stiff and soft parts squeeze over and over, and corners appeared."),
        ("What happened to the dough cubes on a slope? And on flat ground?",
         "On a gentle slope they stayed about 20 cm closer to the landing spot than balls. On flat ground they travelled farther than balls."),
        ("The team studied three wombats. Why would scientists like to look at more?",
         "Three animals might not be typical. If more wombats show the same stiff and soft parts, we can be surer. (Any answer about chance or variety is good.)"),
    ],
    activity=dict(
        title="Cube or ball?",
        text="Work in pairs. Make one cube and one ball from the same amount of play dough, each about as big as a ping-pong ball. "
             "Lean a tray on two books. Let each shape go from the same line, five times. Measure how far it travels each time. "
             "Draw a bar chart. Then try a flat table and a gentle push. Does the cube always win? Compare with the team's own dough test."),
    listen="""Hello! This is Adorable Science. Today: the animal that poops cubes.

Imagine you are walking through the bush in Australia. On top of a rock, you find a little pile of dice. Except... they aren't dice. They are wombat poop!

A wombat is a round, furry animal. It lives in a burrow and eats grass. And it can leave eighty to a hundred of those little cubes in a single day.

So how does it do that? Is there a square hole at the back? No! Scientists looked, and it is perfectly round.

The secret is deeper inside. After the stomach, food travels through a very long, soft tube, called the gut. A team of scientists studied the guts of three wombats. They found that some parts of the tube were stiff, and some parts were soft.

Now squeeze your hand, open it, and squeeze it again. The gut does that too, over and over, for days. The stiff parts move fast. The soft parts move slowly. And bit by bit, the poop gets corners.

But why? Well, wombats like to leave their poop up high, on rocks and logs. Maybe it's a message: I was here! And maybe cubes don't roll off so easily.

The scientists made little cubes and balls out of dough to test it. On a slope, the cubes stayed closer. But on flat ground, the cubes went farther! So we don't know the whole answer yet.

And that's the best part of science. Even poop can have a secret. Bye for now!""",
    experiment=dict(
        title="Which shape stays on the hill?", age="5 and up", minutes=20,
        materials=["Play dough", "A tray or a big book for the hill", "Two or three books to lean it on", "A ruler or a strip of paper"],
        steps=["Make a cube and a ball from the same amount of dough. Make each one about as big as a ping-pong ball.",
               "Lean the tray on one book. That is your hill.",
               "Guess first: which one will stay, and which one will go?",
               "Put each shape at the top and let go. Don't push. Mark where it stops.",
               "Add another book and try again. Is there a hill so steep that even the cube slides?"],
        look="Round things roll. Things with flat sides sit still or slide.",
        why="A cube rests on a whole flat side, so it has to slide or tip over. A ball only touches the hill at one tiny spot. The wombat team did a test like this with dough too.",
        warnings=["Keep play dough away from children under three: small pieces can be swallowed.",
                  "Some home-made and shop-bought doughs contain wheat or a lot of salt. It isn't food, also not for pets."],
        source_title="Ramp Rollers, Science World (Vancouver)", source_url="https://www.scienceworld.ca/resource/ramp-rollers/"),
)

# ---------------------------------------------------------------------------------------------------- dogs
EXTRAS[DOG] = dict(
    sure=dict(
        size="Muscles: 6 dogs and 4 wolves", replication="one",
        change_minds="If the same eyebrow muscle turned out to be common in wolves. Only four wolves were checked for it, so "
                     "looking at more wolves is the test to wait for."),
    words=[
        ("anatomy", "How a body is built: which bones, muscles and other parts it has, and where they are."),
        ("levator anguli oculi medialis", "The Latin name of a tiny muscle. Roughly: the one that lifts the inner corner of the eye."),
        ("fibres", "Very thin threads. A muscle is made of many of them side by side."),
        ("rehomed", "Given a new home with a new family."),
    ],
    easy="""Dogs can make a very special face. They lift the inside of their eyebrows. Their eyes look big and a little sad. We call it puppy-dog eyes.

Scientists wanted to know if wolves can do it too. Dogs come from wolves, a very long time ago.

First they looked at the muscles in the faces of six dogs and four wolves that had already died. The dogs had a small muscle that pulls up the inside of the eyebrow. The wolves had only a few thin threads there.

Then they filmed living dogs and wolves for about two minutes each. The dogs lifted their eyebrows much more often, and much higher.

In another study, scientists watched dogs in animal shelters. The dogs that lifted their eyebrows more found a new home sooner.

Why did dogs get this muscle? Maybe people long ago liked dogs with this face best and looked after them. That is the scientists' idea. It is hard to test, because it happened so long ago.""",
    standard="""You know the look: eyebrows up, eyes wide and sad. Are dogs built for it?

Juliane Kaminski and her colleagues compared the face muscles of six dogs and four wolves that had already died. Nearly everything was the same. The big difference was around the eye. The dogs had a small muscle that lifts the inner eyebrow. In the wolves there were usually only a few thin fibres in that place.

The team also filmed 27 living dogs and nine wolves meeting a stranger, for about two minutes each. A typical dog raised its inner eyebrows ten times, a typical wolf twice. Only dogs made the strongest version.

An earlier study looked at dogs waiting in four rescue shelters. Dogs that raised their inner eyebrows more often were adopted sooner. Wagging did not help: the dogs that wagged for longer tended to wait longer.

The researchers think people preferred dogs with expressive eyebrows, so those dogs did better and had more puppies. That fits the results, but it is a hypothesis: nobody can film what happened thousands of years ago. The shelter study shows that two things go together. It does not prove that the eyebrows caused the adoption.""",
    questions=[
        ("Which part of the face was different in dogs and wolves?",
         "The part around the eye. Dogs had a small muscle that lifts the inner eyebrow; wolves usually had only a few thin fibres there."),
        ("How often did a typical dog and a typical wolf raise their eyebrows in two minutes?",
         "A typical dog ten times, a typical wolf twice."),
        ("What did the shelter study find about wagging?",
         "Wagging did not help. Dogs that wagged for longer tended to wait longer for a home."),
        ("What do the researchers think happened over thousands of years?",
         "People preferred dogs with expressive eyebrows, so those dogs did better. This is their hypothesis."),
        ("Does the shelter study prove that eyebrows cause a dog to be adopted? Why, or why not?",
         "No. It shows that the two go together. Something else could play a part, for example how calm a dog is or how it looks in other ways."),
    ],
    activity=dict(
        title="Draw the waiting time",
        text="The shelter study worked out a curve from its dogs. For a dog that raised its eyebrows 5 times in two minutes the curve gives "
             "about 50 days of waiting, for 10 times about 35 days, for 15 times about 28 days. Plot the three points and join them. "
             "Is it a straight line? What would you guess for 20 times? Then talk about it: these are averages from a curve, so can they tell you how long one real dog will wait?"),
    listen="""Hello! This is Adorable Science. Today: puppy-dog eyes.

You know the face. The eyebrows go up in the middle. The eyes get big, and round, and a little bit sad. And suddenly you are sharing your blanket.

Try it yourself. Can you lift just the inside of your eyebrows? It's tricky!

Dogs are very good at it. And scientists wondered: can wolves do that too? Because every dog, even the tiniest fluffy one, has wolves in its family tree. A very, very long time ago.

So the scientists compared the faces of dogs and wolves. Almost all the muscles were the same. But next to the eye, dogs had a little muscle that pulls the eyebrow up. In the wolves, there were only a few thin threads.

Then they filmed living dogs and living wolves meeting a new person. In two minutes, a typical dog lifted its eyebrows ten times. A typical wolf? Just twice.

And here is something sweet. In another study, scientists watched dogs in animal shelters, waiting for a family. The dogs that lifted their eyebrows more often went home sooner.

Why do dogs have that muscle? The scientists have an idea. Maybe, long ago, people liked the dogs with this face the most, and took good care of them. We can't go back and check, so it's still an idea. A good one.

So next time a dog looks at you like that, you can say: I know how you're doing that! Bye for now!""",
    experiment=None,   # no trustworthy, animal-friendly experiment found for this one
)

# ---------------------------------------------------------------------------------------------------- water bears
EXTRAS[BEAR] = dict(
    sure=dict(
        size="", replication="one",
        change_minds="If other dried water bears were sent into open space and did much worse than the ones that stayed at home, we would have to think again."),
    words=[
        ("tun", "The name for a dried-up water bear: a tiny barrel with its legs pulled in. It looks dead, but it is waiting."),
        ("vacuum of space", "Almost completely empty space: no air to breathe and nothing pressing on your skin."),
        ("low Earth orbit", "A path around the Earth that is not very far up. This spacecraft flew about 270 kilometres high."),
        ("ultraviolet light", "A strong part of sunlight that we can't see. It gives you sunburn. Air blocks a lot of it, but there is no air in space."),
        ("rehydrated", "Given water again after being dry."),
    ],
    easy="""Water bears are tiny animals with eight legs. Most are smaller than a grain of sand. Their other name is tardigrades.

When the place where they live dries out, water bears dry out too. They pull in their legs and turn into a tiny barrel. Then they wait. Some can wait for years. When water comes back, they wake up.

In 2007 scientists sent dried water bears into space on a spacecraft. For ten days they went round the Earth, on the outside, with no air.

Then they came home, and the scientists gave them water. Many of them woke up! They walked around. They even laid eggs, and baby water bears came out.

But one thing was very hard for them: the full light of the Sun. There is no air in space to block the strong part of sunlight. Most of the water bears that got all of it died. Only a few lived.

So water bears are very tough. But they are not magic.""",
    standard="""Tardigrades, or water bears, are eight-legged animals between about 0.1 and 1.5 millimetres long. When their home dries out, they dry out as well. They pull in their legs, shrink into a barrel shape called a tun, and wait. A drop of water can wake them again, sometimes after years.

In September 2007 a team led by Ingemar Jönsson sent dried tardigrades of two species into orbit on a European mission, about 270 kilometres up. For ten days some of them were in the vacuum of space. Others were in the vacuum and in full sunlight too, with its ultraviolet light. A third group stayed on Earth to compare.

Back home, the team added water. The animals that had only met the vacuum did about as well as the ones that had never left. They laid eggs, and the eggs hatched normally. Full sunlight was far harder. Most of those animals died, and only a few survived.

The group that stayed on Earth matters most. Without it, nobody could say whether an animal died because of space or simply because drying out is risky.

Remember that these animals were dried out and asleep. The study does not say that a wet, walking water bear could live in space.""",
    questions=[
        ("What does a water bear do when its home dries out?",
         "It dries out too, pulls in its legs and becomes a tun, a barrel shape. It waits until there is water again."),
        ("Which was harder for the water bears: the vacuum or the full sunlight?",
         "The full sunlight. Most animals that got it died, while the vacuum alone hardly made a difference."),
        ("Why did some water bears stay on Earth?",
         "To compare. They show how many would survive drying out anyway, without a trip to space."),
        ("How did the scientists know that the travellers were really healthy again?",
         "They laid eggs, and the eggs hatched normally."),
        ("Can we say \"water bears can live in space\"? Explain.",
         "Not really. They survived there while dried out and asleep. They didn't eat, move or grow in space."),
    ],
    activity=dict(
        title="Be the scientist: a fair test",
        text="Write three cards: STAYED HOME, SPACE WITHOUT SUNLIGHT, SPACE WITH SUNLIGHT. In groups, decide which two cards you must compare to find out "
             "(1) whether the vacuum is dangerous, (2) whether sunlight in space is dangerous. "
             "Answers: (1) stayed home and space without sunlight, (2) space without sunlight and space with sunlight. "
             "Then take the first card away. Which question can you no longer answer?"),
    listen="""Hello! This is Adorable Science. Today: a very small animal with a very big adventure.

Meet the water bear. It isn't really a bear. It has eight stubby legs and a chubby body, and most of them are smaller than a grain of sand. You'd need a microscope to say hello.

Water bears have a superpower. When everything dries out, they dry out too. They pull in their legs, curl up into a tiny barrel, and wait. And wait. Sometimes for years! Then one drop of water comes along... and they wake up.

So scientists had a wild idea. What if we send them to space?

In two thousand and seven, dried water bears went up with a spacecraft. They went round and round the Earth for ten days, on the outside. No air. No blanket. Nothing.

Then they came home. The scientists gave them water, and watched.

And... wiggle! Many of them woke up. They walked around. They laid eggs, and little water bears hatched.

But not all of them made it. In space there is no air to protect you from the Sun. Most of the water bears that got the full sunlight died. Only a few came through.

And remember, they were fast asleep the whole time. A water bear can't go for a walk in space.

Still, for somebody smaller than a grain of sand, that's quite a trip. Bye for now!""",
    experiment=dict(
        title="Wake up the sleeping yeast", age="7 and up", minutes=60,
        materials=["Two packets of dry baker's yeast", "Two tall clear glasses", "Sugar and a teaspoon", "Warm water from the tap, no hotter than a bath",
                   "A plate or tray to catch the foam"],
        steps=["Look at the dry yeast. Does it look alive?",
               "An adult fills both glasses with warm tap water, about five centimetres deep.",
               "Put a packet of yeast into each glass.",
               "Put one teaspoon of sugar into only one of the glasses. Stir both gently.",
               "Put both on the tray and wait. Look every ten minutes for an hour, and draw what you see."],
        look="Bubbles and foam. Which glass has more?",
        why="Dry yeast is made of living cells that are resting. With water they wake up, and with sugar they have something to eat. The bubbles are gas they make. "
            "Yeast is not an animal and not a water bear, but drying out and waking up again is something they share.",
        warnings=["Use warm tap water only. Never hot or boiling water.", "Don't put a lid on the glass: the gas needs a way out.",
                  "Don't drink it. Pour it down the sink and wash your hands."],
        source_title="Bring a balloon to life, Crick Kids (Francis Crick Institute)", source_url="https://kids.crick.ac.uk/inside-your-cells/grow-some-yeast"),
)

# ---------------------------------------------------------------------------------------------------- rats
EXTRAS[RAT] = dict(
    sure=dict(
        size="", replication="one",
        change_minds="If rats squeaked just as much when they were frightened, or if those brain cells were just as busy with any kind of touch, "
                     "it would not be about tickling and play after all."),
    words=[
        ("kHz", "Short for kilohertz: thousands of tiny shakes every second. The more shakes, the higher the sound."),
        ("bat detector", "A small machine that turns sounds that are too high for us into sounds that we can hear."),
        ("neurons", "Nerve cells. They pass messages to each other, and that is how a brain works."),
        ("somatosensory cortex", "The part of the brain that deals with touch: what you feel, and where on your body."),
    ],
    easy="""Do you giggle when somebody tickles you? Rats do something like it too.

When a person tickles a rat, it squeaks. The squeaks are so high that we can't hear them. Scientists need a special microphone.

Two scientists in Berlin tickled rats on their backs and tummies. The rats squeaked. They came back to the hand. Some even jumped for joy!

The scientists also listened to the rats' brains. One part of the brain is for touch. When the rats were tickled, most cells in one bit of that part got very busy. They were busy during play as well, when the rats chased the hand and nobody touched them.

Then the scientists made the rats a little nervous. Now the tickling hardly worked. The rats squeaked less, and the brain cells were quieter.

So rats are a bit like us. It is no fun to be tickled when you are scared. But is it real laughing? We can't ask a rat, so we don't know how it feels.""",
    standard="""Tickled rats make very high squeaks, at around 50 kilohertz. That is far too high for human ears, so for a long time nobody noticed.

Shimpei Ishiyama and Michael Brecht tickled rats and watched what happened. The rats squeaked, came closer and sometimes jumped without being asked. The researchers call these jumps by a German word, Freudensprünge, which means jumps of joy.

They also recorded cells in the part of the brain that handles touch on the body. Most of those cells became very active during tickling. A few became quieter. The same cells also reacted during play, when nothing touched the rat. That suggests that tickling and play are linked in the brain.

Two more tests helped. When the rats were in a situation that made them anxious, they squeaked less and the cells were calmer. And when the researchers gently activated the deep layer of that brain area, the rats squeaked without being tickled at all.

Is it laughter? The squeaks, the jumping and the chasing look like fun. But an experiment can measure sounds and cells, not feelings. And it was done with rats, so it does not tell us what happens in a tickled person.""",
    questions=[
        ("Why didn't people notice the rats' squeaks for a long time?",
         "They are at around 50 kHz, far too high for human ears."),
        ("Name two things the rats did when they were tickled, besides squeaking.",
         "They came closer or chased the hand, and some jumped (the researchers call it jumps of joy)."),
        ("What happened when the rats were anxious?",
         "They squeaked less, and the brain cells were less active."),
        ("How did the researchers make rats squeak without tickling them?",
         "They gently activated the deep layer of the brain area for touch on the body."),
        ("The article says rats \"giggle\". What was really measured, and what is a guess?",
         "Measured: squeaks, jumps, chasing and brain cell activity. A guess: that it feels like laughing to the rat."),
    ],
    activity=dict(
        title="A number line you can't hear",
        text="Draw a line of 10 centimetres. Each centimetre is 5 kHz, so the line ends at 50. Mark 20 kHz: sounds above it are called ultrasound, and people can't hear them "
             "(Biophysical Society, lesson plan Sound and Pitch). Colour the part that people can hear. Now mark the tickled rat at 50. "
             "How much of the line is silent for us? Talk about what else might be going on around us without anybody noticing."),
    listen="""Hello! This is Adorable Science. Today: do rats giggle?

If I tickle your tummy, you laugh. If I tickle a rat... it seems like nothing happens. Quiet as a mouse. But wait! Put a special microphone next to it, and listen again. Squeak squeak squeak squeak!

Tickled rats make lots of tiny squeaks. They're so high that human ears can't hear them at all.

Two scientists in Berlin wanted to know more. So they had a very good day at work: they tickled rats. On the back, and on the tummy.

And what did the rats do? Did they run away? No! They ran after the hand. Some of them jumped up in the air. The scientists called those jumps... jumps of joy.

At the same time, the scientists listened to the rats' brains. One part of the brain takes care of touch. When the rats were tickled, that part got very busy. And it got busy when they were just playing, too.

Then the scientists tried it when the rats felt nervous. And now? Hardly any squeaks. The tickling didn't work.

That may sound familiar. Tickling is only fun when you feel safe, and when you want it. So always ask first, and stop when somebody says stop.

Are the rats really laughing? They can't tell us. We can count the squeaks, but we can't feel what a rat feels. We can only say: it looks a lot like fun. Bye for now!""",
    experiment=dict(
        title="Make a ruler sing high and low", age="7 and up", minutes=10,
        materials=["A ruler (plastic works well)", "A table"],
        steps=["Put the ruler on the table so that half of it sticks out over the edge.",
               "Hold the part on the table down firmly with your whole hand.",
               "Push the other end down a little and let go. Listen, and look at how it moves.",
               "Now let only a short piece stick out, and do it again. Then a long piece.",
               "Can you put the ruler in order from the lowest sound to the highest?"],
        look="A long piece wobbles slowly and hums low. A short piece shakes fast and sounds higher.",
        why="Sound is made by shaking. The faster something shakes, the higher it sounds. Tickled rats squeak around 50 thousand shakes a second. "
            "Your ruler can't do that, and your ears couldn't hear it.",
        warnings=["Only push the end down a little: a bent ruler can snap.", "Keep faces away from the end of the ruler."],
        source_title="Lesson plan: Sound and Pitch, Biophysical Society", source_url="https://biophysics.org/Portals/0/BPSAssets/Education/Documents/BPS_LessonPlan_SoundPitch_Mar2025_sm.pdf"),
)

# ---------------------------------------------------------------------------------------------------- bumblebees
EXTRAS[BEE] = dict(
    sure=dict(
        size="45 bees in the main test", replication="one",
        change_minds="If bees stopped rolling balls as soon as they lived outdoors with real flowers. These bees lived in a lab, and the team says "
                     "it can't rule out that they rolled balls because there was little else to do."),
    words=[
        ("arena", "A closed-off space for an experiment, a bit like a tiny playground with a lid."),
        ("feeder", "The place where the bees could get their food: sugar water and pollen."),
        ("mammals", "Animals that feed their babies milk, like dogs, whales and people. Bees are insects, not mammals."),
        ("emotional states", "Feelings, or something like feelings, such as being cheerful or scared."),
    ],
    easy="""Puppies play. Kittens play. Do bees play?

Scientists in London built a little playground for bumblebees. There was a path to the food. Next to the path lay small wooden balls. The bees could walk straight to the food. They did not need the balls at all.

But many bees left the path. They climbed onto a ball, held on with their legs and rolled it. Then they did it again! The scientists watched 45 bees. One bee rolled balls 117 times.

They got no food for it. Nobody taught them to do it.

Young bees rolled more balls than older bees. That is like puppies and children, who play more than grown-ups.

In another test, bees could choose between two coloured rooms. They liked the colour where they had found balls before.

So is it play? The scientists say yes: it looks just like play in other animals. Do bees have fun, the way you do? We don't know. But maybe there is more going on in a bee than we thought.""",
    standard="""Play is easy to spot in a puppy. A team at Queen Mary University of London wondered whether an insect could play too.

They connected a bumblebee nest to an arena. A clear path led to sugar water and pollen, as much as the bees wanted. Beside the path lay 18 wooden balls, 15 millimetres wide. Half could roll, and half were stuck down. The bees never had to touch any of them.

Over 18 days the team saw 45 bees roll balls 910 times. Some did it once, one did it 117 times. Most of them came back to the balls on another day, even though they knew where the food was. In a second test, young bees rolled more balls than older ones. In a third, bees that had met balls in a yellow or a blue room later preferred that colour.

Scientists use a checklist for play. It doesn't help you survive right now. You do it for its own sake. It looks different from serious behaviour. You repeat it, but not always in the same way. And you do it when you are not stressed. Ball rolling met all five points.

What does that say about feelings? The team thinks it is one more hint that insects may have something like good moods. But the bees lived in a lab. The team can't rule out that they rolled balls because they had little else to do.""",
    questions=[
        ("How do we know the bees weren't rolling balls to get food?",
         "The path to the food was clear, there was plenty of it, and rolling a ball earned them nothing."),
        ("How many bees did the team watch in the main test, and how many rolls did they count?",
         "45 bees and 910 rolls."),
        ("Which bees rolled more balls: young ones or older ones?",
         "Young ones, a bit like young mammals that play more."),
        ("Why were some of the balls stuck down?",
         "To compare. If bees only wanted to look at the balls or climb on them, the stuck ones would do just as well."),
        ("The bees lived in a lab. Why does that matter?",
         "Wild bees have flowers to visit and other things to do. They might not roll balls at all, so we can't be sure it happens outside."),
    ],
    activity=dict(
        title="Is it play? Use the checklist",
        text="Write the five points on the board: it doesn't help you survive right now; you do it for its own sake; it looks different from serious behaviour; "
             "it is repeated but not always the same; you are not stressed. In groups, test these: a kitten chasing a string, a person brushing their teeth, "
             "a crow pecking at food, a child skipping, a bumblebee rolling a ball. Which ones get five ticks? Where do you disagree, and what would you need to see to decide?"),
    listen="""Hello! This is Adorable Science. Today: bees with toys.

What's your favourite toy? A ball, maybe? Then you have something in common with a bumblebee.

Scientists in London built a tiny playground, next to a bumblebee nest. There was a path, and at the end of the path there was lunch. Sugar water and pollen. Yum.

Beside the path, they put little wooden balls. The bees didn't need them. They could walk straight past to lunch.

But look! Here comes a bee. She stops. She climbs up on a ball. She holds on with all her legs, and... she rolls it. Round and round. Then she lets go, and does it again.

Forty-five bees did it. One of them did it a hundred and seventeen times! Nobody gave them a treat. Nobody showed them how.

And do you know who rolled the most? The young bees. Just like puppies and kittens, and children.

So were they playing? Scientists have a list for that. Are you doing it for no other reason? Do you do it again and again? Are you calm, and not scared or hungry? The bees got a tick every time.

Does a bee have fun, the way you have fun? We don't know. A bee can't tell us. And these bees lived in a lab, so we don't know if wild bees do it too.

But the next time a bumblebee bumbles by, let it bumble. It may have a busy day. Or it may be looking for a ball! Bye for now!""",
    experiment=dict(
        title="Three minutes with a flower", age="7 and up", minutes=15,
        materials=["Flowers outdoors, in a garden, a park or a pot", "Paper and a pencil", "A watch or a phone for the time"],
        steps=["Choose a dry day that is not too cold or windy. Sit down a big step away, so that your shadow doesn't fall on the flowers.",
               "Choose a small patch, about as big as half a sheet of paper.",
               "Watch it for three minutes. Make a mark for every visitor that lands: bee, butterfly, fly or somebody else.",
               "Nobody came? Write down zero. Zero is a real result.",
               "Try another kind of flower. Which one is more popular?"],
        look="Who comes, how long they stay, and whether they visit the flower next door.",
        why="Watching and counting without touching is how scientists study animals too. The bee team counted every single roll. One count tells you little. If you do it again on other days, you can start to see a pattern.",
        warnings=["Look, don't touch. Never catch bees, block their way or go near a nest. Most bumblebees ignore people, but females can sting.",
                  "If somebody is allergic to stings, choose something else or watch through a window.",
                  "Sun hat, water, and stay where your adult can see you."],
        source_title="How to count pollinators, University of Illinois", source_url="https://publish.illinois.edu/cupollinators/how-to-count-pollinators/"),
)

# ---------------------------------------------------------------------------------------------------- words to borrow
# Suggestions for writers on the extras desk ("Bea found these words in your article"). They are only offered to the
# writer, who can change them; a word is public only as part of a word list that a Lab Director approved.
GLOSSARY = {
    "peer-reviewed": "Checked by other scientists before it was published.",
    "preprint": "A study that is already online, but that other scientists haven't checked yet.",
    "hypothesis": "A careful guess that you can test.",
    "control group": "The group that gets no treatment, so there is something to compare with.",
    "placebo": "A pretend treatment, like a sugar pill, used to compare with the real one.",
    "species": "One kind of living thing. Lions are a species, and house cats are another.",
    "genome": "All of the instructions for building and running a living thing, written in its DNA.",
    "gene": "One instruction in the DNA of a living thing.",
    "DNA": "The long, thin molecule in cells that holds the instructions for a living thing.",
    "protein": "A tiny working part that cells build. Proteins do most of the jobs in a body.",
    "enzyme": "A helper in the body that makes a chemical reaction go faster.",
    "bacteria": "Living things made of one tiny cell. Some make us ill, many are useful.",
    "virus": "A tiny particle that can only copy itself inside a living cell.",
    "immune system": "The body's defence team against germs.",
    "neurons": "Nerve cells. They pass messages to each other, and that is how a brain works.",
    "molecule": "A tiny group of atoms holding on to each other.",
    "atom": "One of the tiny building blocks that everything is made of.",
    "photon": "The smallest possible bit of light.",
    "galaxy": "A huge family of stars, gas and dust, held together by gravity.",
    "exoplanet": "A planet that goes round a star that isn't our Sun.",
    "light-year": "How far light travels in one year: about nine and a half million million kilometres.",
    "orbit": "The path of one thing around another in space.",
    "gravity": "The pull between things. It keeps you on the ground and the Moon near the Earth.",
    "fossil": "What is left of a living thing from very long ago, turned to stone or pressed into it.",
    "carbon dioxide": "A gas that we breathe out and that burning makes. It keeps warmth in the air.",
    "ecosystem": "All the living things in a place, together with the place itself.",
    "larva": "The young form of some animals, like a caterpillar before it becomes a butterfly.",
    "evolution": "How living things change over many, many generations.",
    "average": "The sum of all the numbers, shared out equally.",
    "algorithm": "A list of steps that a computer follows.",
}

# the recordings in theme/assets (Kokoro, a computer voice, made on our own PC from the listen texts above): file, seconds
for _title, _file, _secs in ((WOMBAT, "listen-wombat.mp3", 102), (DOG, "listen-dog.mp3", 101), (BEAR, "listen-bear.mp3", 94), (RAT, "listen-rat.mp3", 94), (BEE, "listen-bee.mp3", 97)):
    EXTRAS[_title]["audio"] = (_file, _secs)
