# AI-Assisted Development Record

## Event Ticket Booking System (Evently)

This document is a concise record of how AI tools supported the
development of Evently. It describes the work at a high level; it is
not a prompt archive or a transcript of private conversations.

## Tools and development phases

### ChatGPT — initial development and submission preparation

During the initial development phase, through commit
[`0ab389a`](https://github.com/Sabari-bala/evently-ticket-booking/commit/0ab389a59cf35c5641000a45527a0bf6abd57856),
I used ChatGPT (OpenAI) as a technical assistant. It supported
requirement breakdown, project setup, Django configuration and
backend development, authentication and booking workflows, test
design, React integration, debugging, and project documentation.

I reviewed the suggestions, made implementation decisions, edited
and integrated the project files, and ran the application and tests
as the work progressed.

### DeepSeek — availability correction, regression coverage, and final verification

During the later hardening phase, reflected in commits
[`9ecd238`](https://github.com/Sabari-bala/evently-ticket-booking/commit/9ecd23835edf706a98ac8d4198da5d99318002e5),
[`7e8faec`](https://github.com/Sabari-bala/evently-ticket-booking/commit/7e8faecde9b116f83c37cb848dffaf2fdbfc9d25),
and
[`3784d66`](https://github.com/Sabari-bala/evently-ticket-booking/commit/3784d666aecdbca92c67e5bb937a2b851e1157ba),
I used DeepSeek to help investigate and refine the event seat-availability
logic and its regression coverage.

The work included:

1. **Availability as a derived value:** Corrected event updates so
   available seats are calculated from total seats minus tickets in
   confirmed bookings, rather than trusting a client-supplied value.
   Event creation initializes available seats to total capacity.
2. **Capacity validation:** Prevented total capacity from being reduced
   below confirmed bookings and rejected supplied availability values
   that would imply an impossible capacity. Other client-supplied
   availability values are replaced with the calculated value.
3. **Admin interface:** Removed the editable available-seats field
   and explained that availability is calculated automatically.
4. **Regression tests:** Added coverage for capacity changes, attempts
   to override availability, cancelled-booking exclusion, and adding
   seats to events.
5. **Refactoring and defensive handling:** Reused
   `Event.confirmed_booking_tickets()` in the service and serializer,
   and added tests for duplicate event-code handling and propagation
   of unrelated database integrity errors.
6. **Final documentation:** Updated the reported test and coverage
   results to match the final successful CI run.

## Developer responsibility

I remained responsible for the project decisions and final result.
I reviewed AI suggestions, edited and integrated code, ran development
commands, checked application behaviour, executed tests, and reviewed
the CI results. AI suggestions were treated as assistance, not as
verification; changes were retained after checking them against the
project's requirements and tests.

## Final verification

The final successful GitHub Actions run on `main`
([run 49143495673](https://github.com/Sabari-bala/evently-ticket-booking/actions/runs/49143495673))
reported:

- Backend tests: **97 passed**.
- Backend application coverage: **100%** (508 statements, 0 missed).
- Frontend lint: **0 warnings and 0 errors**.
- Frontend production build: **successful**.

The Django system check also reported no issues during local
verification.

## Engineering reflection

The availability issue reinforced the importance of keeping business
rules on the server and treating confirmed booking records as the
source of truth for remaining capacity. Regression tests helped check
both valid updates and attempts to create impossible inventory states.

The final availability tests were added alongside the implementation
and follow-up refactoring commits. The commit history should not be
read as a separate red-green-refactor commit for every test.

## Transparency

This file is an AI-use summary. It is not a verbatim conversation
export, and no private ChatGPT or DeepSeek conversation threads or
full chat transcripts are included.
