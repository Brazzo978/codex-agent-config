# Advisor after a real stall

The primary normally reasons, acts, and verifies on its own. It may request a brief independent view when focused work is failing to converge: a bug survives plausible fixes, observed behavior contradicts the current explanation, or a difficult GUI/design problem remains unresolved after concrete attempts. It should pass the attempts and evidence to the advisor so the advisor can break the impasse.

Do not consult for every thought, ordinary uncertainty, initial plan, model-agnostic task, GUI mention, or completed phase. An explicit user request for a second opinion is also sufficient, without waiting for failure.

## Select the advisor

Use Sol or Astra at the minimum sufficient effort through XHigh. A standard technical question starts at an index of 52. Select the least expensive suitable profile. For visual comparisons, multimedia or GUI design require Astra 6.3 directly. Use a specialized heavy fit only when warranted. Refuse Max, Ultra and Persistent even on explicit requests.

## Evidence and one scoped question

Send what is not working, what has already been tried, the relevant observations/errors/screenshots, the constraints, and one precise question. Ask for a short recommendation, strongest reason, main risk/tradeoff, and the next useful check.

The resolver enforces an observed-stall input for automatic advice:

```text
python <skill-dir>/scripts/select_profile.py --mode advisor --advisor-fit gui --stalled-on "The layout still clips at 200% zoom after trying both sizing approaches; screenshots show the same failure" --consult-reason "Which constraint is causing this and what should I check next?"
```

Use `--advisor-fit heavy` only for a genuinely exceptional specialized blocker. In that lane, `--difficulty deep` selects Astra Medium when Low is insufficient; `--difficulty high` selects Astra High when the scoped blocker needs depth beyond Medium. Use exceptional for XHigh. If the user directly asks for advice, `--advisor-requested` permits consultation without a prior stall; it must not be set merely because the model is uncertain.

The resolver selects a profile and returns a consultation contract; it does not start agents. The primary supplies the question and performs the permitted spawn.

## Keep the consultation brief

Normally ask for at most 250 words or 3-5 bullets, unless the user asks for more. The advisor does not implement, edit files, or delegate. Read-only inspection is allowed only when needed and within the assigned scope.

Start with one consultation about the blocker. A follow-up needs a material new fact or an unresolved contradiction; no routine panel, recursive consultation, or advice at every step. The primary assesses the answer against evidence, decides what to try, and verifies whether it works.
