# Discovery: FDA pre-check for customs brokers

**The problem (a guess so far).** When imported goods are regulated by the FDA, a customs
broker has to send details that the customer's papers may leave out: who made the goods,
where they'll be delivered, how they're packed. Someone has to notice the gap and chase the
customer.

**Where the guess comes from.** The FDA publishes the
[mistakes it sees most often](https://www.fda.gov/industry/entry-submission/common-entry-submission-errors)
on these filings. One short call with a broker pointed the same way.

**What I don't know yet.** How often papers arrive incomplete, how long the chasing takes,
and whether brokers' own software already catches it.

**What I'm building.** A demo that reads a made-up invoice and bill of lading, runs eight
checks from the FDA's list, and writes the email asking for what's missing. A person approves
everything.

**It works if** it catches all 30 planted mistakes with no false alarms, and a broker can
tell me something specific that's wrong with it.

**Out of scope.** Filing anything, choosing FDA or tariff codes, and real documents.
