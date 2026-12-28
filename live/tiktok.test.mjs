process.env.TEST = "1"; process.argv[2] = "x"; const { zuwachs } = await import("./tiktok.mjs"); const { default: test } = await import("node:test"), { default: a } = await import("node:assert/strict");
const d = (n, g = "7", u = "1") => ({ user: { userId: u }, giftId: 5655, groupId: g, repeatCount: n, giftDetails: { diamondCount: 1 } });
test("seria liczy każdą różę raz", () => { a.deepEqual([1, 2, 5, 5, 3].map((n) => zuwachs(d(n), 1).plus), [1, 1, 3, 0, 0]); a.equal(zuwachs(d(4, "8"), 1).plus, 4); a.equal(zuwachs(d(2, "7", "2"), 1).plus, 2); });
