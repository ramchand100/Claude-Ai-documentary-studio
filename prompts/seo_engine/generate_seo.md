Documentary title: $title

Full script (with section names, useful for chapter timing/topics):
$script_text

Approximate section durations in seconds, in order: $section_durations

Generate the full publishing package.

Return ONLY JSON matching this shape:

{
  "description": "YouTube description, 3-6 short paragraphs",
  "keywords": ["search-relevant keyword phrase", "..."],
  "chapters": [
    {"timestamp": "00:00", "title": "chapter title"}
  ],
  "tags": ["specific tag", "..."],
  "pinned_comment": "a genuine discussion-starting comment from the channel",
  "community_post": "a short teaser post for the community tab",
  "shorts_ideas": ["a self-contained short/reel concept drawn from one moment in the documentary", "..."],
  "instagram_carousel_ideas": ["a slide-by-slide carousel concept summarizing one insight from the documentary", "..."],
  "linkedin_summary": "a professional-audience rewrite of the core insight, 3-5 sentences",
  "newsletter_summary": "a newsletter-style summary with a hook line and 2-3 sentences of context, written for subscribers who haven't watched yet"
}

Compute chapter timestamps by accumulating the given section durations in
order, starting at 00:00.
