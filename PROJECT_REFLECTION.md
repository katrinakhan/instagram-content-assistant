# Project Reflection: Instagram Content Automation

## How I approached the project

I chose to automate part of my weekly Instagram workflow. The original goal was to prepare a post every Thursday at 4:40 PM for my nutrition and fitness account, `@hnfathima`.

I divided the project into a few stages:

1. Created a bank of fitness and nutrition post ideas and captions.
2. Used Python to rotate through the content so that a different post could be prepared each week.
3. Used Pillow to generate an Instagram graphic automatically.
4. Added a schedule for Thursdays at 4:40 PM.
5. Explored Selenium as a way to upload the post to Instagram.
6. Changed the final workflow to preview-only after considering the risk of Instagram detecting automated posting.
7. Reviewed screenshots of my real Instagram feed and redesigned the sample to match its red, black, yellow and white style.

The final workflow prepares an image and caption for me, but I review and upload them manually.

## What was hard?

The hardest part was understanding and matching the visual identity of my Instagram account. Instagram did not make the public posts fully accessible without logging in, so the first design was based on an incorrect assumption. It used green and gold, looked too empty and did not match my feed.

After I provided screenshots, it became clear that my content uses:

- Bold yellow and red text
- Black and red backgrounds
- Busy, energetic Reel covers
- Fitness demonstrations or a person as the main visual
- Short and practical health-related hooks

Another difficult part was Selenium automation. Instagram's page structure can change, login challenges or two-factor authentication may appear, and automated behaviour can lead to account restrictions. This makes browser automation less reliable and riskier than normal Python file automation.

## What was easy?

Creating the weekly schedule and organising the content were relatively easy. Python made it straightforward to:

- Store captions in a JSON file
- Select the next post in a sequence
- Generate and save image files
- Print a caption for copying into Instagram
- Schedule an action for Thursday at 4:40 PM

It was also easy to keep the project safe by using preview mode and preventing the program from clicking the final Share button.

## How might I improve the next project?

For a future version, I would:

- Collect brand colours, fonts and example posts before designing anything.
- Ask for the required image dimensions and content format at the beginning.
- Create two or three design samples before building the complete automation.
- Add a simple interface where I can choose a topic and preview the image and caption.
- Include an approval folder with statuses such as `draft`, `approved` and `posted`.
- Check that the headline remains readable in Instagram's smaller grid preview.
- Use the official Instagram Graph API if automatic publishing becomes necessary and the account is eligible.
- Add automated spelling, caption-length and hashtag checks.

## My biggest learning from today

My biggest learning was that automation is not only about making code work. It must also match the user's real workflow, brand and safety requirements.

The first technically working image was still unsuccessful because it did not match my actual Instagram style. Seeing real examples before creating the design was more important than guessing from limited profile information.

I also learned that full automation is not always the best solution. A semi-automated process—where Python prepares the post and I approve and upload it manually—is safer and gives me more control.

## What would I do differently next time?

If I tackled this project again, I would begin by reviewing screenshots of the account and writing down the exact requirements:

- Brand colours: red, black, yellow and white
- Content area: fitness, nutrition and fat loss
- Format: energetic Instagram Reel cover
- Posting time: Thursday at 4:40 PM
- Publishing method: manual after preview and approval

I would then make one accurate sample and get approval before building the content rotation and scheduling features. I would also avoid creating Selenium posting functionality until confirming that full automatic posting was genuinely needed.

This approach would reduce rework, produce a better result sooner and keep the Instagram account safer.
