# CV and job matcher

A command-line tool that checks how well a CV covers the requirements in a job
advert, and shows the line of the CV behind each judgement.

## How it works

```
CV (PDF) -> extract text -> redact -> preview and confirm -> one chunk per bullet
         -> embed and store (ChromaDB)

Job advert -> LLM lists the requirements (checked with pydantic)
           -> retrieve the 5 closest CV chunks for each
           -> LLM judges met / partial / missing and quotes its evidence
           -> code verifies each quote and calculates the score
```


**Score:** met = 1, partial = 0.5, missing = 0. Must-haves count twice as much as
nice-to-haves. A quote that is not found in the CV counts as missing. The score
describes how the CV covers one advert. It does not predict getting the job.

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Create a `.env` file with these three settings, for any OpenAI-compatible service:

```
LLM_BASE_URL=
LLM_API_KEY=
LLM_MODEL=
```

Put your CV and job adverts in `data/`, which Git ignores.

## Usage

```bash
# Once, and again whenever the CV changes
.venv/bin/python store.py data/cv.pdf

# For each job advert
.venv/bin/python score.py data/job.txt
```

## Privacy

- Only known CV sections are kept, so the header is dropped. Emails, phone
  numbers and links matching common patterns are masked.
- You see the redacted text and must type `y` before anything is stored.
- Embeddings are made on your computer.
- The job advert, and the CV chunks retrieved for each requirement, are sent to
  the LLM service. Employers and project names are not removed.

## Tests

```bash
.venv/bin/python -m unittest discover -s tests -t .
```

The tests use made-up data and make no model calls.

## Evaluation

I labelled each requirement as met, partial or missing before seeing the model's
answer, then compared.

```bash
.venv/bin/python evaluate.py prepare data/job.txt      # then fill in my_label
.venv/bin/python evaluate.py run data/job.labels.csv
```

| Set | Agreement | Too generous | Too strict |
|---|---|---|---|
| 2 adverts, first version of the judging prompt | 48/67 (72%) | 10 | 9 |
| Same 2 adverts, after adding rules | 53/67 (79%) | 7 | 7 |
| 1 new advert, not used to write the rules | 18/24 (75%) | 1 | 5 |

How to read this:

- The 79% is likely optimistic, because the rules were written after looking at
  the mistakes on those adverts.
- The samples are small, with one CV, one person labelling and one run each.
- There is no "before" figure for the new advert.
- Retrieval has not yet been compared with sending the whole CV.

## Known limitations

- Only single-column CVs are supported. Other layouts may be read in the wrong
  order. Scanned (image-only) CVs are not supported.
- Section headings must be in the list in `redact.py`. An unlisted heading is
  treated as ordinary text.
- Text in the right-hand column, such as dates, locations and link labels, is
  dropped from titles and bullets when there is a wide gap before it.
- Some PDFs lose spaces between words, which can weaken retrieval.
- Phone masking expects a `+` country code or a Hong Kong number. Names and
  addresses inside kept sections are not masked.
- Quote checking shows that the words are in the CV, not that they support the
  requirement.
- Retrieval can miss relevant bullets, which the model then never sees.
- Results can differ between runs.
