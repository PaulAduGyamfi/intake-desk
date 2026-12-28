# Discovery: FDA pre-check for customs brokers

**Where things stand.** I've called two small customs brokers. One wasn't interested. The
other said they wouldn't walk me through their business, but they'd look at a working demo.
Partway through that call, someone there was asked to get a filing to the FDA right away.
That's the only real work I've seen so far.

**The problem (still a guess).** Goods that fall under the FDA need details that importers'
papers often leave out, such as the manufacturer, the delivery address, or packaging. The
broker finds the gap late and has to go back to the customer for it.

**Why I think so.** The FDA publishes a list of the
[errors it sees most often](https://www.fda.gov/industry/entry-submission/common-entry-submission-errors)
in these filings, led by missing registration numbers and missing manufacturer details. The
urgent request I overheard points the same way, but it's a single moment from a single day.

**What I don't know yet.** How many FDA shipments a broker handles in a week, how often the
papers arrive incomplete, how long the follow-up takes, and whether their filing software
already flags the gaps. Commercial tools already cover some of this, so a small tool has to
fit one shop's workflow closely.

**What I'm building.** A demo that reads a made-up invoice and bill of lading, runs six
checks based on the FDA's list, and drafts an email asking the customer for whatever is
missing. A person reviews and approves everything before it goes anywhere.

**It works if** it catches all 30 planted mistakes with no false alarms, and a broker who
tries it can point to something specific it gets wrong or a problem that matters more.

**Ground rules.** Client records are confidential, and preparing customs filings for others
requires a broker's license. So the tool is for licensed brokers to use, and it only ever
sees made-up documents.

**Out of scope.** Filing anything, choosing FDA or tariff codes, and real documents.
