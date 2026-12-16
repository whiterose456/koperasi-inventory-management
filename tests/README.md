# Testing Notes

Testing should be performed against a controlled PostgreSQL test database or carefully selected demo records.

## Minimum checks

- [ ] Database connection succeeds with valid credentials.
- [ ] Missing or invalid configuration produces a readable error.
- [ ] Dashboard values match direct SQL results.
- [ ] Item search returns database records.
- [ ] Invalid sale quantity (zero or negative) is rejected.
- [ ] Sale exceeding available stock is rejected.
- [ ] Successful sale decreases stock correctly.
- [ ] Successful sale creates exactly one corresponding stock movement.
- [ ] If movement insertion fails, stock update is rolled back.
- [ ] Read-only screens do not modify database records.

## Safety

Never run destructive tests against the only copy of the project database. Do not use real stock as a test fixture without permission. Record the initial and final stock values for any demo transaction.
