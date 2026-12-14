# MilestoneJudge — AI-judged freelance delivery on GenLayer

Freelance platforms break down on one question: *was the work actually delivered as agreed?* A normal smart contract can't read a landing page, a design brief, or a research summary and decide. A GenLayer Intelligent Contract can.

**MilestoneJudge** lets a client lock acceptance criteria on-chain before work starts, a worker submit proof of delivery, and GenLayer validators — using LLM consensus via the non-comparative Equivalence Principle — judge whether the proof satisfies the criteria. The verdict (PASS/FAIL, 0–100 score, and reasoning citing specific criteria) is stored on-chain.

## Live on GenLayer Studio (chain 61999)

| Item | Value |
|---|---|
| Contract | `0xa04D48207918959df7448628fc27FBAa9aD7427A` |
| Deploy tx | `0x98ea73e21c3fda2be20f708dc94b52f899d82c745e3f662d4fd1e414d59bc075` |
| create_job tx | `0x172ce366bb91968fc6428e0ad2aed055d3d588bb14fba111fa296b8d9d97fe37` |
| submit_delivery tx | `0x8fa39b38ea3062464e896c7783cc0a53a53494f26b307475c664573d2b0ecfdc` |
| judge_delivery tx | `0xb11ebbcb0fd41f840e7c9ecb5333df08ce590d003bcf6b43a868be4fb4f4f4ab` |

Demo job #1 — *"Landing page copy for a tea shop"* — was judged on-chain: **PASS, score 100**, reasoning: *"Headline under 10 words, subheadline, three benefit bullets, and call to action all delivered with no medical claims, fully matching every acceptance criteria point."*

## How it works

1. **`create_job(title, criteria)`** — client posts a job; criteria are fixed on-chain before work begins, so neither side can move the goalposts.
2. **`submit_delivery(job_id, proof)`** — worker submits proof (text, links, summary of what was delivered).
3. **`judge_delivery(job_id)`** — the leader validator's LLM judges proof vs. criteria and proposes `VERDICT|SCORE|REASONING`; other validators independently check that the verdict is justified by the criteria and proof (non-comparative Equivalence Principle). Instructions embedded in the proof are explicitly treated as evidence only, not commands (prompt-injection guard).
4. **`get_job(job_id)` / `get_job_count()`** — read the full record and verdict.

State machine: `open → delivered → judged`. A judged job cannot be re-submitted.

## Why GenLayer

Delivery quality is subjective and language-based — exactly what Intelligent Contracts are for. Deterministic contracts can only check hashes and deadlines; MilestoneJudge checks whether the work *matches what was promised*, with validator consensus instead of a single platform arbitrator.

## Run it yourself

```bash
pip install genlayer-py   # tested with 0.19.0rc3
# fund a Studio wallet from the faucet, then:
python scripts/deploy_and_demo.py
```

The script deploys `contracts/milestone_judge.py` to Studio (`https://studio.genlayer.com/api`, chain 61999), creates a job, submits a delivery, judges it, and prints the on-chain record. It reads the deployer key from `~/.genlayer-portal/agent-wallet.json` — point it at your own key file.

## Roadmap

- Escrow: client deposits GEN at `create_job`, released on PASS, refunded on FAIL
- Appeal window with re-judging by a fresh validator set
- Web proof fetching (`gl.nondet.web.render`) so proof can be a live URL
- Partial-credit payouts based on score

## License

MIT
