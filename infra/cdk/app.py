#!/usr/bin/env python3

import aws_cdk as cdk

from stacks.melamina_budget_stack import MelaminaBudgetStack


app = cdk.App()

stage = app.node.try_get_context("stage") or "dev"
prefix = app.node.try_get_context("prefix") or "melamina-budget-dev"

MelaminaBudgetStack(
    app,
    f"MelaminaBudgetStack-{stage}",
    stage=stage,
    prefix=prefix,
    env=cdk.Environment(
        account=app.node.try_get_context("account"),
        region=app.node.try_get_context("region") or "us-east-1",
    ),
)

app.synth()
