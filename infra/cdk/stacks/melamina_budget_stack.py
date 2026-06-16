from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from aws_cdk import (
    CfnOutput,
    Duration,
    RemovalPolicy,
    Stack,
    Tags,
    aws_apigatewayv2 as apigwv2,
    aws_apigatewayv2_integrations as apigwv2_integrations,
    aws_dynamodb as dynamodb,
    aws_iam as iam,
    aws_lambda as lambda_,
    aws_logs as logs,
    aws_s3 as s3,
)
from constructs import Construct


@dataclass(slots=True)
class StackConfig:
    stage: str
    prefix: str


class MelaminaBudgetStack(Stack):
    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        *,
        stage: str,
        prefix: str,
        **kwargs,
    ) -> None:
        super().__init__(scope, construct_id, **kwargs)

        self.config = StackConfig(stage=stage, prefix=prefix)
        self._apply_mandatory_tags()

        quotes_bucket = self._build_quotes_bucket()
        quotes_table = self._build_quotes_table()
        quote_lambda = self._build_quote_lambda(quotes_bucket, quotes_table)

        api = self._build_http_api(quote_lambda)
        self._outputs(
            api.api_endpoint,
            quotes_bucket.bucket_name,
            quotes_table.table_name,
            quote_lambda.function_name,
        )

    def _apply_mandatory_tags(self) -> None:
        Tags.of(self).add("Project", "melamina-budget-app")
        Tags.of(self).add("Environment", self.config.stage)
        Tags.of(self).add("ManagedBy", "agent")
        Tags.of(self).add("Owner", "human")

    def _build_quotes_bucket(self) -> s3.Bucket:
        return s3.Bucket(
            self,
            "QuotesBucket",
            bucket_name=f"{self.config.prefix}-quotes-{self.account}-{self.region}",
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            encryption=s3.BucketEncryption.S3_MANAGED,
            enforce_ssl=True,
            versioned=False,
            public_read_access=False,
            removal_policy=RemovalPolicy.RETAIN,
            auto_delete_objects=False,
        )

    def _build_quotes_table(self) -> dynamodb.Table:
        return dynamodb.Table(
            self,
            "QuotesMetadataTable",
            table_name=f"{self.config.prefix}-quotes-metadata",
            partition_key=dynamodb.Attribute(
                name="quote_id", type=dynamodb.AttributeType.STRING
            ),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
            removal_policy=RemovalPolicy.RETAIN,
        )

    def _build_quote_lambda(
        self, bucket: s3.Bucket, table: dynamodb.Table
    ) -> lambda_.Function:
        repo_root = Path(__file__).resolve().parents[3]
        lambda_asset_dir = repo_root / "build" / "lambda"
        if not lambda_asset_dir.exists():
            raise FileNotFoundError(
                "Lambda package not found. Run `python scripts/build_lambda_package.py` first."
            )
        function_name = f"{self.config.prefix}-generate-quote-pdf"

        lambda_log_group = logs.LogGroup(
            self,
            "GenerateQuotePdfLogGroup",
            log_group_name=f"/aws/lambda/{function_name}",
            retention=logs.RetentionDays.ONE_MONTH,
            removal_policy=RemovalPolicy.RETAIN,
        )

        lambda_role = iam.Role(
            self,
            "GenerateQuotePdfRole",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com"),
        )

        lambda_role.add_to_policy(
            iam.PolicyStatement(
                actions=["logs:CreateLogStream", "logs:PutLogEvents"],
                resources=[f"{lambda_log_group.log_group_arn}:*"],
            )
        )
        lambda_role.add_to_policy(
            iam.PolicyStatement(
                actions=["s3:PutObject", "s3:GetObject"],
                resources=[f"{bucket.bucket_arn}/*"],
            )
        )
        lambda_role.add_to_policy(
            iam.PolicyStatement(
                actions=["dynamodb:PutItem"],
                resources=[table.table_arn],
            )
        )

        function = lambda_.Function(
            self,
            "GenerateQuotePdfFunction",
            function_name=function_name,
            runtime=lambda_.Runtime.PYTHON_3_12,
            handler="services.quote_pdf_lambda.handler.lambda_handler",
            code=lambda_.Code.from_asset(str(lambda_asset_dir)),
            timeout=Duration.seconds(30),
            memory_size=1024,
            role=lambda_role,
            environment={
                "STAGE": self.config.stage,
                "QUOTES_BUCKET_NAME": bucket.bucket_name,
                "QUOTES_TABLE_NAME": table.table_name,
                "QUOTES_BUCKET_PREFIX": "quotes",
                "DOWNLOAD_URL_TTL_SECONDS": "900",
                "LOG_LEVEL": "INFO",
            },
        )
        function.node.add_dependency(lambda_log_group)
        return function

    def _build_http_api(self, quote_lambda: lambda_.Function) -> apigwv2.HttpApi:
        integration = apigwv2_integrations.HttpLambdaIntegration(
            "GenerateQuotePdfIntegration",
            quote_lambda,
        )

        api = apigwv2.HttpApi(
            self,
            "QuotesHttpApi",
            api_name=f"{self.config.prefix}-quotes-api",
            cors_preflight=apigwv2.CorsPreflightOptions(
                allow_headers=["content-type", "authorization", "x-api-key"],
                allow_methods=[
                    apigwv2.CorsHttpMethod.POST,
                    apigwv2.CorsHttpMethod.OPTIONS,
                ],
                allow_origins=["*"],
                max_age=Duration.hours(1),
            ),
        )

        api.add_routes(
            path="/quotes",
            methods=[apigwv2.HttpMethod.POST],
            integration=integration,
        )

        return api

    def _outputs(
        self,
        api_endpoint: str,
        bucket_name: str,
        table_name: str,
        function_name: str,
    ) -> None:
        CfnOutput(self, "ApiBaseUrl", value=api_endpoint)
        CfnOutput(self, "QuotesBucketName", value=bucket_name)
        CfnOutput(self, "QuotesMetadataTableName", value=table_name)
        CfnOutput(self, "GenerateQuotePdfFunctionName", value=function_name)
