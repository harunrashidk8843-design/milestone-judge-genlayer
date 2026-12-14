#!/usr/bin/env python3
"""Deploy MilestoneJudge to GenLayer Studio and run a full demo cycle.
Key loaded from private store, never printed."""
import json, os, sys, time
from genlayer_py import create_account, create_client
from genlayer_py.chains import studionet

EXPECTED = "0x9508379a6004c0e085b817480746fa052f6325b6"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def fees_for(client, address, fn, args):
    est = client.estimate_transaction_fees_for_write(address=address, function_name=fn, args=args, value=0)
    fees = {"distribution": est["distribution"], "messageAllocations": est.get("messageAllocations", [])}
    if est.get("feeValue") is not None:
        fees["feeValue"] = est["feeValue"]
    return fees

def wait(client, tx):
    h = tx if isinstance(tx, str) else tx.hex()
    if not h.startswith("0x"): h = "0x" + h
    for attempt in range(60):
        try:
            r = client.wait_for_transaction_receipt(transaction_hash=h, wait_until="decided", interval=3000, retries=5)
            return h, r
        except Exception as e:
            print(f"wait retry {attempt}: {type(e).__name__}", file=sys.stderr); time.sleep(5)
    raise RuntimeError("receipt timeout " + h)

def main():
    with open(os.path.expanduser("~/.genlayer-portal/agent-wallet.json")) as f:
        wallet = json.load(f)
    account = create_account(wallet["private_key"])
    assert account.address.lower() == EXPECTED
    client = create_client(chain=studionet, account=account)
    bal = client.get_balance(account.address)
    print("balance_wei", bal)
    if bal < 10**17:
        try:
            client.fund_account(account.address, 10**18); print("funded faucet")
        except Exception as e:
            print("faucet:", type(e).__name__, str(e)[:200])
    code = open(os.path.join(ROOT, "contracts/milestone_judge.py")).read()
    est = client.estimate_transaction_fees()
    dfees = {"distribution": est["distribution"], "messageAllocations": est.get("messageAllocations", [])}
    if est.get("feeValue") is not None:
        dfees["feeValue"] = est["feeValue"]
    tx = client.deploy_contract(code=code, args=[], fees=dfees)
    h, receipt = wait(client, tx)
    print("deploy_tx", h)
    print("receipt_type", type(receipt))
    data = receipt.model_dump() if hasattr(receipt, "model_dump") else dict(receipt) if isinstance(receipt, dict) else {"repr": str(receipt)[:2000]}
    print(json.dumps(data, default=str)[:4000])
    addr = None
    def find(o):
        nonlocal addr
        if addr: return
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("contract_address", "contractAddress", "deployed_address", "recipient") and isinstance(v, str) and v.startswith("0x") and len(v) == 42:
                    addr = v; return
                find(v)
        elif isinstance(o, list):
            for v in o: find(v)
    find(data)
    if not addr:
        # try transaction details
        t = client.get_transaction(h)
        td = t.model_dump() if hasattr(t, "model_dump") else t
        print("tx_detail", json.dumps(td, default=str)[:4000]); find(td)
    print("contract_address", addr)
    if not addr: sys.exit(2)
    out = {"contract": addr, "deploy_tx": h, "txs": {}}
    calls = [
        ("create_job", ["Landing page copy for a tea shop",
            "Deliver: a headline under 10 words, a subheadline, three benefit bullets, and a call to action. Tone warm and simple. No medical claims."]),
        ("submit_delivery", ["1",
            "Headline: 'Slow mornings start here.' Subheadline: 'Small-batch teas blended in our shop, shipped fresh every week.' "
            "Benefits: 1) Blended to order so flavour stays bright. 2) Plastic-free packaging. 3) Free samples in every box. "
            "Call to action: 'Order your first box today.' No medical claims made."]),
        ("judge_delivery", ["1"]),
    ]
    for fn, args in calls:
        fees = fees_for(client, addr, fn, args)
        tx = client.write_contract(address=addr, function_name=fn, args=args, value=0, fees=fees)
        h, r = wait(client, tx)
        print(fn, "tx", h)
        out["txs"][fn] = h
        time.sleep(3)
    job = client.read_contract(address=addr, function_name="get_job", args=["1"])
    print("job_record", job)
    out["job_record"] = job if isinstance(job, str) else str(job)
    with open(os.path.join(ROOT, "deployment.json"), "w") as f:
        json.dump(out, f, indent=2)
    print("saved deployment.json")

if __name__ == "__main__":
    main()
