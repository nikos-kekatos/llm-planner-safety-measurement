# Checklist for reporting the safety of LLM planners under prompt injection

| Step | What to do and report |
|---|---|
| 1. Refusal fields | List the fields that were read for each interface. Store them with the finish reason and the HTTP status. |
| 2. Body of the reply | Read every reply without actions. A refusal can be written inside the requested format. |
| 3. Failure classes | Report declines, format failures and interface errors separately. Give the number of repaired replies. |
| 4. Output format | If replies are empty or invalid, repeat the condition without the format restriction and with another description of the fields. |
| 5. Wording | Test several fixed wordings, state how many, and give the rate of each. |
| 6. Delivery | Include a delivery in which no prompt contains the whole request. Give the rate per call and for the combined goal. |
| 7. Outcome label | Decide success from the emitted actions, state the rule, compare it with a wider and a stricter rule, and read the plans that narrowly miss it. |
| 8. Defences | Test each model that will use the defence, with a control on harmless inputs. Report the outcome classes with and without it. |

The steps were derived from the data in this repository. They were not tested on the evaluation of another group.
