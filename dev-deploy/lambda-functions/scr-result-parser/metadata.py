# Prowler 체크 메타데이터
# 자동 생성됨 - 578개 체크 항목 (설명 + 권장사항 포함)

CHECK_METADATA = {
    'accessanalyzer_enabled': {
        "title": 'IAM Access Analyzer is enabled',
        "severity": 'Low',
        "description": '**IAM Access Analyzer** presence and status are evaluated per account and Region. An analyzer in `ACTIVE` state indicates continuous analysis of supported resources and IAM activity to identify external, internal, and unused access.',
        "service": 'accessanalyzer',
        "recommendation": 'Enable **IAM Access Analyzer** across all accounts and active Regions (*or organization-wide*). Operate on least privilege: continuously review findings, remove unintended access, and trim unused permissions. Use archive rules sparingly, integrate reviews into change/CI/CD workflows, and enforce separation of duties on policy changes.'
    },
    'accessanalyzer_enabled_without_findings': {
        "title": 'IAM Access Analyzer analyzer is active and has no active findings',
        "severity": 'Low',
        "description": '**IAM Access Analyzer** analyzers are in `Active` state and currently report zero `Active` findings within their scope of monitored resources.',
        "service": 'accessanalyzer',
        "recommendation": 'Enable **IAM Access Analyzer** in all relevant Regions and org/account scopes. Triage every `Active` finding:\n- Remove unintended access by tightening resource and trust policies\n- Enforce **least privilege** and separation of duties\n- Archive only validated, intended access\n- Continuously monitor and automate reviews'
    },
    'account_maintain_current_contact_details': {
        "title": 'AWS account contact information is current',
        "severity": 'Medium',
        "description": '**AWS account contact information** is current for the **primary contact** and the **alternate contacts** for `security`, `billing`, and `operations`, with accurate email addresses and phone numbers.',
        "service": 'account',
        "recommendation": 'Adopt:\n- **Primary** and **alternate contacts** for `security`, `billing`, `operations`\n- Shared, monitored aliases and SMS-capable phone numbers (non-personal)\n- Centralized management across accounts with periodic reviews\n- **Least privilege** for who can modify contact data\n- Regular reachability tests and documented ownership'
    },
    'account_maintain_different_contact_details_to_security_billing_and_operations': {
        "title": 'AWS account has distinct Security, Billing, and Operations contact details, different from each other and from the root contact',
        "severity": 'Medium',
        "description": '**AWS account alternate contacts** are defined for **Security**, **Billing**, and **Operations** with `name`, `email`, and `phone`. The finding evaluates that all three exist, are distinct from one another, and differ from the **primary (root) contact**.',
        "service": 'account',
        "recommendation": 'Maintain distinct, monitored **Security**, **Billing**, and **Operations** alternate contacts that differ from the root contact.\n- Use team aliases and 24x7 phones\n- Review and test contact paths regularly\n- Centralize at org level for consistency\n\nApplies **operational resilience** and **separation of duties**.'
    },
    'account_security_contact_information_is_registered': {
        "title": 'AWS account has security alternate contact registered',
        "severity": 'Medium',
        "description": 'Account settings contain a **Security alternate contact** in Alternate Contacts (name, `EmailAddress`, `PhoneNumber`) for targeted AWS security notifications.',
        "service": 'account',
        "recommendation": 'Define and maintain a **Security alternate contact**:\n- Use a monitored alias (e.g., `security@domain`) and team phone\n- Apply to every account (prefer Org-wide automation)\n- Review after org/personnel changes and test delivery\n- Document ownership and escalation paths\nAlign with **incident response** and **least privilege** principles.'
    },
    'account_security_questions_are_registered_in_the_aws_account': {
        "title": '[DEPRECATED] AWS root user has security challenge questions configured',
        "severity": 'Medium',
        "description": '[DEPRECATED] **AWS account root** configuration may include legacy **security challenge questions** for support identity verification. This evaluates whether those questions are set on the account. *New configuration is discontinued by AWS and remaining support for this feature is time-limited.*',
        "service": 'account',
        "recommendation": 'Favor stronger recovery instead of KBA:\n- Enforce **MFA for root** and minimize root use\n- Keep **alternate contacts** and root email current and protected\n- Establish a tightly controlled **break-glass role**, applying least privilege and separation of duties\n- Document and test recovery procedures; monitor root activity'
    },
    'acm_certificates_expiration_check': {
        "title": 'ACM certificate expires in more than the configured threshold of days',
        "severity": 'High',
        "description": '**ACM certificates** are assessed for **time to expiration** against a configurable threshold. Certificates close to end of validity or already expired are surfaced, covering those attached to services and, *if in scope*, unused ones.',
        "service": 'acm',
        "recommendation": 'Adopt **automated certificate lifecycle management**: prefer **ACM-issued certs with auto-renewal**, or integrate imports with an automated renewal/rotation pipeline. Track expirations with alerts, enforce **least privilege** for cert operations, remove unused certs, and test rollovers to avoid downtime.'
    },
    'acm_certificates_transparency_logs_enabled': {
        "title": 'ACM certificate is imported or has Certificate Transparency logging enabled',
        "severity": 'Medium',
        "description": '**ACM-issued certificates** are checked for **Certificate Transparency (CT) logging** being enabled. Certificates with type `IMPORTED` are excluded from evaluation.',
        "service": 'acm',
        "recommendation": 'Enable **CT logging** on all ACM-issued public certificates to maintain transparency and rapid revocation.\n\nMonitor CT logs for your domains and alert on unexpected issuances. For sensitive internal names, favor private PKI or non-public hostnames instead of disabling CT, and apply **defense in depth** with short certificate lifetimes.'
    },
    'acm_certificates_with_secure_key_algorithms': {
        "title": 'ACM certificate uses a secure key algorithm',
        "severity": 'High',
        "description": '**ACM certificates** are evaluated for the **public key algorithm and size**, identifying those that use weak parameters such as `RSA-1024` or ECDSA `P-192`. Certificates using `RSA-2048+` or ECDSA `P-256+` meet the secure baseline.',
        "service": 'acm',
        "recommendation": 'Use **strong algorithms**: `RSA-2048+` or ECDSA `P-256/P-384`. Replace weak or legacy certificates and prevent their use via policy.\n\nPrefer ECDSA where compatible, apply **least privilege** to private keys, enforce modern TLS policies, and automate renewal to maintain cryptographic strength.'
    },
    'apigateway_restapi_authorizers_enabled': {
        "title": 'API Gateway REST API has an authorizer at API level or all methods are authorized',
        "severity": 'Medium',
        "description": '**API Gateway REST APIs** are evaluated for **access control**: an **API-level authorizer** is present, or all resource methods use an authorization mechanism. Methods marked `NONE` indicate unauthenticated access.',
        "service": 'apigateway',
        "recommendation": 'Require **authentication** on every method: use **Cognito user pools**, **Lambda authorizers**, or **IAM**; avoid `NONE`.\n- Enforce **least privilege** with scoped policies\n- Use **private endpoints** or resource policies for internal APIs\n- Add **rate limiting** and **WAF** for defense in depth'
    },
    'apigateway_restapi_cache_encrypted': {
        "title": 'API Gateway REST API stage cache data is encrypted at rest',
        "severity": 'Medium',
        "description": 'API Gateway REST API stages with caching have **cache data encrypted at rest**. The evaluation targets stages where caching is enabled and verifies that stored responses are protected via the `Encrypt cache data` setting.',
        "service": 'apigateway',
        "recommendation": '- Enable **encryption at rest** for any cached stage (`Encrypt cache data`).\n- Apply **least privilege** to stage administration and cache invalidation.\n- Avoid caching sensitive endpoints; use short TTLs and scheduled cache flushes for **defense in depth**.'
    },
    'apigateway_restapi_client_certificate_enabled': {
        "title": 'API Gateway REST API stage has client certificate enabled',
        "severity": 'Medium',
        "description": '**API Gateway stage** has a **client certificate** configured so HTTP/S integrations can perform **mutual TLS** and authenticate API Gateway to the backend',
        "service": 'apigateway',
        "recommendation": 'Enable **mutual TLS** from API Gateway to the backend with a **client certificate**, and configure the backend to trust only that identity. Apply **zero trust** and **least privilege**: block public access to the backend, restrict networks, rotate certificates, and monitor authentication failures.'
    },
    'apigateway_restapi_logging_enabled': {
        "title": 'API Gateway REST API stage has logging enabled',
        "severity": 'Medium',
        "description": '**API Gateway REST API stages** with **stage logging** enabled to emit execution or access logs to CloudWatch',
        "service": 'apigateway',
        "recommendation": 'Enable **CloudWatch Logs** for all API Gateway stages, using `ERROR` or `INFO` as appropriate. Include request IDs (e.g., `$context.requestId`). Enforce **least privilege** on logs, set **retention** and **alerts** for anomalies. Avoid sensitive data in logs and use **defense in depth** with tracing.'
    },
    'apigateway_restapi_public': {
        "title": 'API Gateway REST API endpoint is private',
        "severity": 'Medium',
        "description": '**Amazon API Gateway REST APIs** are evaluated for endpoint exposure: **internet-accessible** endpoints versus **private VPC-only** access via interface VPC endpoints (`AWS PrivateLink`).',
        "service": 'apigateway',
        "recommendation": 'Prefer **private** REST APIs reachable via interface VPC endpoints (`PRIVATE`).\n\n*If public access is required*, apply **least privilege** and **defense in depth**:\n- Restrict with resource policies (`aws:SourceVpc`/`aws:SourceVpce`)\n- Enforce strong auth (IAM, Cognito, or authorizers)\n- Add AWS WAF, throttling, usage plans, and comprehensive logging'
    },
    'apigateway_restapi_public_with_authorizer': {
        "title": 'API Gateway REST API with a public endpoint has an authorizer configured',
        "severity": 'Medium',
        "description": '**API Gateway REST APIs** exposed to the Internet are evaluated for an attached **authorizer** that enforces caller identity (Lambda authorizer or Cognito user pool) on method invocations.\n\nFocus is on whether public endpoints require authenticated requests rather than accepting anonymous calls.',
        "service": 'apigateway',
        "recommendation": 'Enforce **authentication** on all Internet-facing APIs by attaching an **authorizer** (Cognito user pool or Lambda) that validates tokens and scopes.\n\nApply defense in depth:\n- Restrictive resource policies and IP controls\n- WAF, throttling, quotas, rate limits\n- Least-privilege backend access and comprehensive logging'
    },
    'apigateway_restapi_tracing_enabled': {
        "title": 'API Gateway REST API stage has X-Ray tracing enabled',
        "severity": 'Low',
        "description": '**API Gateway REST API stages** have **AWS X-Ray active tracing** enabled to sample incoming requests and produce distributed traces across connected services.',
        "service": 'apigateway',
        "recommendation": 'Enable **X-Ray active tracing** on all API Gateway stages and propagate trace context through downstream services.\n\nUse prudent sampling, correlate traces with logs/metrics, and alert on errors/latency. Apply **least privilege** to X-Ray access and use **defense in depth** for observability.'
    },
    'apigateway_restapi_waf_acl_attached': {
        "title": 'API Gateway stage has a WAF Web ACL attached',
        "severity": 'Medium',
        "description": '**Amazon API Gateway (REST API)** stages are assessed for an associated **AWS WAF web ACL**. The finding reflects whether a `web ACL` is linked at the stage level.',
        "service": 'apigateway',
        "recommendation": 'Attach an **AWS WAF web ACL** to each exposed stage and apply **defense in depth**:\n- Use managed rule groups and tailored allow/deny lists\n- Apply rate limiting to throttle abuse\n- Enforce least-privilege network exposure\n- Continuously tune rules using logs and metrics\n*Validate changes to reduce false positives.*'
    },
    'apigatewayv2_api_access_logging_enabled': {
        "title": 'API Gateway V2 API stage has access logging enabled',
        "severity": 'Medium',
        "description": '**API Gateway v2** stages have **access logging** configured to capture request details and deliver them to a logging destination (e.g., CloudWatch Logs or Firehose). The evaluation looks for logging being enabled at each API stage.',
        "service": 'apigatewayv2',
        "recommendation": 'Enable **stage-level access logging** to a centralized destination and use structured formats. Apply appropriate retention and restrict log access per **least privilege**. Integrate logs with monitoring and alerts to detect anomalies, and complement with **defense in depth** controls.'
    },
    'apigatewayv2_api_authorizers_enabled': {
        "title": 'API Gateway V2 API has an authorizer configured',
        "severity": 'Medium',
        "description": '**API Gateway v2 APIs** use **authorizers** (JWT/Cognito or Lambda) to authenticate requests. This evaluates whether an API has an authorizer configured to control access to its routes.',
        "service": 'apigatewayv2',
        "recommendation": 'Enable an **authorizer** (JWT/Cognito or Lambda) so only authenticated principals can invoke routes.\n- Enforce **least privilege** with scopes/claims or policy decisions\n- Apply **defense in depth** with resource policies, throttling, and WAF\n- Avoid public routes unless explicitly required'
    },
    'appstream_fleet_default_internet_access_disabled': {
        "title": 'AppStream fleet has default internet access disabled',
        "severity": 'Medium',
        "description": '**Amazon AppStream fleets** are assessed for the `EnableDefaultInternetAccess` setting, identifying fleets where streaming instances have default Internet connectivity.',
        "service": 'appstream',
        "recommendation": 'Disable default Internet access (`EnableDefaultInternetAccess=false`) and place fleets in **private subnets**. Provide egress via **NAT gateways** or proxies, enforce **egress filtering**, and apply **least privilege** and **zero trust** to restrict outbound traffic. Use private connectivity to AWS services where possible.'
    },
    'appstream_fleet_maximum_session_duration': {
        "title": 'AppStream fleet maximum user session duration is less than 10 hours',
        "severity": 'Medium',
        "description": "**AppStream fleets** enforce a **maximum user session duration**. This finding evaluates each fleet's configured limit against a threshold-default `10 hours` (`36000` seconds)-and identifies fleets whose session duration exceeds that limit.",
        "service": 'appstream',
        "recommendation": 'Configure the **maximum session duration** to `<= 10 hours` (e.g., `600` minutes) or less based on data sensitivity. Prefer shorter limits, enforce **reauthentication** on renewal, apply **least privilege**, and enable **idle timeouts**. Monitor session activity as part of **defense in depth**.'
    },
    'appstream_fleet_session_disconnect_timeout': {
        "title": 'AppStream fleet session disconnect timeout is 5 minutes or less',
        "severity": 'Medium',
        "description": '**AppStream fleets** are evaluated for `DisconnectTimeoutInSeconds` being at or below `300` seconds (5 minutes), which defines how long a streaming session remains active after a user disconnects.',
        "service": 'appstream',
        "recommendation": 'Set `DisconnectTimeoutInSeconds` to `300` or less across fleets. Pair with a short `IdleDisconnectTimeoutInSeconds`, require re-authentication on reconnect, and enforce **least privilege**. Monitor session events and use **defense in depth** (network restrictions, device posture) to reduce takeover risk.'
    },
    'appstream_fleet_session_idle_disconnect_timeout': {
        "title": 'AppStream fleet session idle disconnect timeout is 10 minutes or less',
        "severity": 'Medium',
        "description": "**Amazon AppStream fleets** are evaluated for the **idle disconnect timeout** setting, confirming it is configured to `10 minutes` (`<=600s`) or less before inactive users are dropped and the session's `disconnect_timeout` window begins.",
        "service": 'appstream',
        "recommendation": 'Configure an **idle disconnect timeout 10 minutes**. Pair with a short `disconnect_timeout`, require **re-authentication** on reconnect, and enforce **least privilege**. Monitor session metrics and adjust per role to balance **security**, **cost**, and **user experience**.'
    },
    'appsync_field_level_logging_enabled': {
        "title": 'AWS AppSync API has field-level logging set to ALL or ERROR',
        "severity": 'Medium',
        "description": '**AWS AppSync GraphQL APIs** have **field-level logging** configured at the resolver level. The check looks for log levels of `ERROR` or `ALL` to confirm field resolution events are recorded.',
        "service": 'appsync',
        "recommendation": '- Enable field-level logging at least `ERROR`; raise to `INFO`/`DEBUG`/`ALL` only for troubleshooting.\n- Enforce **least privilege** on the logging role.\n- Avoid sensitive data in logs; limit verbose content.\n- Set retention and consider log **sampling** to balance visibility and cost.'
    },
    'appsync_graphql_api_no_api_key_authentication': {
        "title": 'AWS AppSync GraphQL API does not use API key authentication',
        "severity": 'High',
        "description": '**AWS AppSync GraphQL APIs** are examined for the default authorization type. The finding indicates an API configured with `API_KEY` instead of IAM, Cognito, OIDC, or Lambda authorizers.',
        "service": 'appsync',
        "recommendation": 'Replace `API_KEY` with stronger modes and apply least privilege:\n- **AWS_IAM** for service-to-service\n- **Cognito User Pools** or **OIDC** for end users\n- **Lambda authorizer** for custom logic\n*If guest access is unavoidable*, limit to read-only fields, enforce throttling, use short key lifetimes, and apply schema-level authorization.'
    },
    'athena_workgroup_encryption': {
        "title": 'Athena workgroup encrypts query results in S3 with server-side encryption',
        "severity": 'Medium',
        "description": '**Athena workgroups** are evaluated for **encryption of query results** to confirm result data is stored encrypted at rest, whether saved in Amazon S3 or via managed query results',
        "service": 'athena',
        "recommendation": 'Enable and enforce **workgroup result encryption** with **AWS KMS customer managed keys** (`SSE_KMS` or managed results with a KMS key). Set a minimum encryption level and prevent client overrides. Apply **least privilege** to key and result access, rotate keys, and audit usage to maintain defense in depth.'
    },
    'athena_workgroup_enforce_configuration': {
        "title": 'Athena workgroup enforces workgroup configuration and cannot be overridden by client-side settings',
        "severity": 'Medium',
        "description": "**Athena workgroups** that set `enforce_workgroup_configuration=true` apply the **workgroup's settings** to every query, overriding client-side options for results location, expected bucket owner, encryption, and control of objects written to the results bucket.",
        "service": 'athena',
        "recommendation": 'Set `enforce_workgroup_configuration=true` to centralize control.\n\nRequire **encrypted results** (prefer **SSE-KMS**), restrict output to approved S3 locations with expected bucket owner, and apply **least privilege**. Monitor results access and logs as part of **defense in depth**.'
    },
    'athena_workgroup_logging_enabled': {
        "title": 'Amazon Athena workgroup has CloudWatch logging enabled',
        "severity": 'Medium',
        "description": '**Athena workgroups** publish **query metrics** to CloudWatch. This evaluation determines whether each workgroup has query activity logging enabled in CloudWatch.',
        "service": 'athena',
        "recommendation": 'Enable and enforce **CloudWatch query logging** for all workgroups (`PublishCloudWatchMetricsEnabled`).\n- Apply least privilege to logs and encrypt at rest\n- Set retention and anomaly alerts\n- Correlate with **CloudTrail** for user attribution\n- Centralize logs to a monitoring account'
    },
    'autoscaling_find_secrets_ec2_launch_configuration': {
        "title": '[DEPRECATED] EC2 Auto Scaling launch configuration user data contains no secrets',
        "severity": 'Critical',
        "description": '[DEPRECATED] EC2 Auto Scaling launch configurations are analyzed for **secrets** embedded in `User Data`, such as passwords, tokens, or API keys in bootstrapping scripts.',
        "service": 'autoscaling',
        "recommendation": 'Never place secrets in `User Data`.\n- Use a managed secret store with an instance role to fetch at runtime\n- Enforce **least privilege**, rotate secrets, and avoid writing secrets to logs\n- Prefer short-lived, scoped credentials and layer controls for **defense in depth**'
    },
    'autoscaling_group_capacity_rebalance_enabled': {
        "title": 'Amazon EC2 Auto Scaling group has Capacity Rebalancing enabled',
        "severity": 'Medium',
        "description": '**EC2 Auto Scaling groups** use **Capacity Rebalancing** to act on EC2 `rebalance` recommendations by launching replacement Spot instances and terminating at-risk ones after they are healthy.\n\n*Assesses whether this proactive replacement behavior is enabled.*',
        "service": 'autoscaling',
        "recommendation": 'Enable **Capacity Rebalancing** for ASGs that use Spot.\n\nApply resilience practices:\n- Prefer `price-capacity-optimized` allocation\n- Keep headroom below `MaxSize`\n- Use lifecycle hooks to drain/deregister\n- Design stateless, interruption-tolerant workloads (least privilege and defense-in-depth for dependencies)'
    },
    'autoscaling_group_elb_health_check_enabled': {
        "title": 'Auto Scaling group associated with a load balancer has ELB health checks enabled',
        "severity": 'Low',
        "description": "EC2 Auto Scaling groups attached to a load balancer are evaluated for **ELB-based health checks** that use the load balancer's target health instead of instance-only checks.",
        "service": 'autoscaling',
        "recommendation": 'Enable **ELB health checks** for Auto Scaling groups behind load balancers to reflect real client reachability. Apply **high availability** and **defense in depth** by:\n- Using application-appropriate LB probes\n- Tuning grace and threshold settings to avoid flapping\n- Monitoring health metrics and alerts'
    },
    'autoscaling_group_launch_configuration_no_public_ip': {
        "title": 'Auto Scaling group associated launch configuration does not assign a public IP address',
        "severity": 'High',
        "description": '**Amazon EC2 Auto Scaling groups** are evaluated to determine whether their associated **launch configuration** assigns **public IP addresses** to instances (e.g., `AssociatePublicIpAddress=true`).',
        "service": 'autoscaling',
        "recommendation": 'Place instances in private subnets and disable public addressing (`AssociatePublicIpAddress=false`). Publish services via **load balancers** or **private endpoints**, enforce **least privilege** security groups, and use **SSM**, VPN, or a hardened bastion for admin access. Prefer **launch templates** to standardize network controls.'
    },
    'autoscaling_group_launch_configuration_requires_imdsv2': {
        "title": 'Auto Scaling group enforces IMDSv2 or disables the instance metadata service',
        "severity": 'High',
        "description": 'Amazon EC2 Auto Scaling launch configurations are evaluated for **Instance Metadata Service** settings. Instances should have the metadata endpoint `enabled` with `http_tokens=required` (enforcing **IMDSv2**), or have the metadata service `disabled`.\n\nAllowing `http_tokens=optional` or omitting the version leaves legacy access enabled.',
        "service": 'autoscaling',
        "recommendation": 'Require **IMDSv2** for Auto Scaling-launched instances by setting `http_tokens=required` when metadata is `enabled`. *If metadata is not needed*, disable it.\n\nApply **least privilege** to instance roles, set IMDSv2 as an account default, and use **defense in depth** (egress filtering, SSRF protections) to limit exposure.'
    },
    'autoscaling_group_multiple_az': {
        "title": 'Auto Scaling group uses multiple Availability Zones',
        "severity": 'Medium',
        "description": '**EC2 Auto Scaling groups** use **multiple Availability Zones** within a Region, with instances distributed across more than one zone rather than confined to a single zone.',
        "service": 'autoscaling',
        "recommendation": 'Distribute each group across at least two **Availability Zones** to design for failure. Use a load balancer to spread traffic and health-based replacement to sustain capacity. Apply **resilience** and **fault isolation** principles so service continues during zonal degradation.'
    },
    'autoscaling_group_multiple_instance_types': {
        "title": 'Auto Scaling group spans multiple Availability Zones and has multiple instance types per Availability Zone',
        "severity": 'Medium',
        "description": '**EC2 Auto Scaling groups** are evaluated for using **multiple instance types** in each **Availability Zone** and spanning more than one AZ.\n\nGroups are identified when every AZ defines at least two instance types; groups with any AZ using a single or no type, or confined to one AZ, are noted.',
        "service": 'autoscaling',
        "recommendation": 'Adopt a **mixed instances** strategy for resilience:\n- Use diverse instance families and sizes per AZ\n- Distribute capacity across multiple AZs\n- Favor allocation approaches that tolerate spot/on-demand scarcity\nApply **redundancy** and **fault tolerance** principles and validate scaling policies to avoid single points of capacity failure.'
    },
    'autoscaling_group_using_ec2_launch_template': {
        "title": 'Amazon EC2 Auto Scaling group uses an EC2 launch template',
        "severity": 'Medium',
        "description": '**EC2 Auto Scaling groups** use an **EC2 launch template** directly or via a `mixed instances policy` to define instance configuration and versioned settings.',
        "service": 'autoscaling',
        "recommendation": 'Adopt **launch templates** for all Auto Scaling groups and include them in any `mixed instances policy`. Use versioning with approvals, enforce hardened defaults (least privilege roles, secure metadata like `IMDSv2`, encrypted storage), and apply change control to ensure consistency and defense in depth.'
    },
    'awslambda_function_inside_vpc': {
        "title": 'Lambda function is deployed inside a VPC',
        "severity": 'Low',
        "description": '**AWS Lambda function** uses **VPC networking** with specified subnets and security groups, rather than the default Lambda-managed network.\n\nPresence of a VPC association (`vpc_id`) indicates private connectivity to VPC resources.',
        "service": 'awslambda',
        "recommendation": 'Attach functions to a VPC with private subnets and restrictive security groups to enforce **least privilege** and egress control.\n- Prefer **VPC endpoints** for AWS services\n- Use NAT only when necessary\n- Spread subnets across AZs for resilience\n- Govern with IAM conditions requiring `VpcIds`, `SubnetIds`, and `SecurityGroupIds`.'
    },
    'awslambda_function_invoke_api_operations_cloudtrail_logging_enabled': {
        "title": 'Lambda function Invoke API calls are recorded by CloudTrail',
        "severity": 'Low',
        "description": "**AWS Lambda** function invocations are recorded as **CloudTrail data events** when trails include `AWS::Lambda::Function` resources.\n\nThe finding reflects whether a function's `Invoke` activity is being logged by an eligible trail.",
        "service": 'awslambda',
        "recommendation": 'Enable **CloudTrail data event logging** for `AWS::Lambda::Function` to capture `Invoke` calls across required Regions and accounts. Apply **least privilege** selectors to scope events, centralize logs with strong retention, and integrate alerts for anomalous invokes as part of **defense in depth**.'
    },
    'awslambda_function_no_secrets_in_code': {
        "title": 'Lambda function code contains no hardcoded secrets',
        "severity": 'Critical',
        "description": '**Lambda function code** is analyzed for **embedded secrets** across files in the deployment package, detecting patterns like API keys, passwords, tokens, and connection strings. Findings reference file names and line numbers where potential secrets appear.',
        "service": 'awslambda',
        "recommendation": 'Use **AWS Secrets Manager** (or Parameter Store) to store secrets and retrieve at runtime; never put them in code or Lambda env vars.\n- Apply **least privilege** IAM\n- Enable **rotation**\n- Prevent secret logging; encrypt\n- Add CI/CD secret scanning'
    },
    'awslambda_function_no_secrets_in_variables': {
        "title": 'Lambda function environment variables do not contain secrets',
        "severity": 'Critical',
        "description": "AWS Lambda function environment variables are analyzed for content that resembles **secrets** (API keys, tokens, passwords). Pattern-based detection highlights potential hardcoded credentials present in the function's environment.",
        "service": 'awslambda',
        "recommendation": 'Do not store secrets in environment variables or code. Use **AWS Secrets Manager** or **Parameter Store** with encryption, fetch at runtime using **least privilege** IAM, and prefer short-lived creds via **IAM roles**.\n\nRotate keys, limit configuration read access, and apply **defense in depth** with logging and alerts for secret access.'
    },
    'awslambda_function_not_publicly_accessible': {
        "title": 'Lambda function resource-based policy does not allow public access',
        "severity": 'Critical',
        "description": '**AWS Lambda** function resource-based policies are assessed for **public access**. The finding identifies policies with wildcard or empty `Principal` that allow actions like `lambda:InvokeFunction` to any principal.',
        "service": 'awslambda',
        "recommendation": 'Remove public principals from function policies. Grant access only to specific accounts, roles, or services using fixed ARNs and **least privilege**. Add conditions like `AWS:SourceAccount` and `AWS:SourceArn` to constrain service triggers. Enforce **separation of duties** and monitor access for **defense in depth**.'
    },
    'awslambda_function_url_cors_policy': {
        "title": 'Lambda function URL CORS does not allow wildcard origins (*)',
        "severity": 'Medium',
        "description": '**Lambda function URL** CORS policy is reviewed for `AllowOrigins`. The presence of `*` indicates a wide origin allowance in the CORS configuration.',
        "service": 'awslambda',
        "recommendation": 'Apply least privilege to CORS:\n- Restrict `AllowOrigins` to trusted domains; avoid `*`\n- Limit `AllowMethods`/`AllowHeaders`; disable `AllowCredentials` unless required\n- Prefer authenticated access (e.g., `AWS_IAM`) and enforce resource policies for defense in depth'
    },
    'awslambda_function_url_public': {
        "title": 'Lambda function URL is not publicly accessible',
        "severity": 'High',
        "description": '**AWS Lambda function URLs** are assessed to determine whether `AuthType` enforces **AWS IAM authentication** or permits **public invocation**.\n\nApplies to functions with a function URL and highlights when requests must be authenticated and authorized via IAM principals.',
        "service": 'awslambda',
        "recommendation": 'Enforce `AWS_IAM` on function URLs and apply **least privilege**:\n- Grant `lambda:InvokeFunctionUrl` only to required principals\n- Avoid `*` principals or broad conditions\n- Limit CORS to trusted origins and methods\n- Set reserved concurrency to contain abuse\n\nConsider **defense in depth** (WAF/CDN or private access) for Internet use.'
    },
    'awslambda_function_using_supported_runtimes': {
        "title": 'Lambda function uses a supported runtime',
        "severity": 'Medium',
        "description": '**Lambda functions** using **obsolete runtimes**-such as `python3.8`, `nodejs14.x`, `go1.x`, `ruby2.7`-are identified against a curated list of deprecated runtime identifiers.',
        "service": 'awslambda',
        "recommendation": 'Upgrade to **supported LTS runtimes** (AL2/AL2023) and include runtime upgrades in a secure SDLC.\n\nTest in staging, deploy via versions/aliases, and keep dependencies current. Monitor deprecation notices. Apply guardrails to block deprecated `runtime` values and allow only approved runtimes, aligning with **defense in depth**.'
    },
    'awslambda_function_vpc_multi_az': {
        "title": 'Lambda function is configured with VPC subnets in at least two Availability Zones',
        "severity": 'Medium',
        "description": "**AWS Lambda** functions attached to a VPC use subnets that span at least the required number of **Availability Zones** (`2` by default).\n\nThe evaluation counts the unique AZs of the function's configured subnets.",
        "service": 'awslambda',
        "recommendation": 'Distribute VPC-connected functions across subnets in `2` distinct AZs to ensure **fault tolerance**.\n- Choose subnets from different AZs\n- Avoid AZ-pinned configs or fixed IPs\n- Provide per-AZ egress/endpoints and routing\n- Regularly test AZ failover\nAligns with **resilience** and **defense in depth**.'
    },
    'backup_plans_exist': {
        "title": 'At least one AWS Backup plan exists',
        "severity": 'Low',
        "description": '**AWS Backup** is assessed for the existence of at least one **backup plan** that schedules and retains recovery points for selected resources.\n\nThe evaluation determines whether any plan is configured; when none is found-even if backup vaults exist-the absence of a plan is noted.',
        "service": 'backup',
        "recommendation": 'Establish and enforce **backup plans** for critical workloads:\n- Define schedules, retention, and lifecycle to meet RPO/RTO\n- Use tagging to include all required resources by policy\n- Enable cross-Region/account copies and immutability where feasible\n- Apply least privilege to backup roles\n- Regularly test restores and review reports'
    },
    'backup_recovery_point_encrypted': {
        "title": 'AWS Backup recovery point is encrypted at rest',
        "severity": 'Medium',
        "description": "**AWS Backup recovery points** are evaluated for **encryption at rest** using the backup vault's KMS configuration. Items lacking vault-level encryption are highlighted, regardless of the source resource's encryption.",
        "service": 'backup',
        "recommendation": 'Encrypt all recovery points with **KMS**, preferring **customer-managed keys** for rotation and control. Apply **least privilege** to keys and vaults, require encrypted copies across accounts/Regions, and continuously monitor for unencrypted artifacts. Use `aws/backup` or `CMEK` consistently.'
    },
    'backup_reportplans_exist': {
        "title": 'At least one AWS Backup report plan exists',
        "severity": 'Low',
        "description": '**AWS Backup** environments with existing backup plans are assessed for the presence of at least one **report plan** that generates `jobs` or `compliance` reports.',
        "service": 'backup',
        "recommendation": 'Establish and maintain **report plans** to continuously monitor backup activity and policy adherence.\n- Apply least privilege to report storage\n- Include relevant accounts and Regions for coverage\n- Review reports routinely and alert on anomalies\n- Enforce separation of duties between backup admins and auditors'
    },
    'backup_vaults_encrypted': {
        "title": 'AWS Backup vault is encrypted at rest',
        "severity": 'Medium',
        "description": '**AWS Backup vaults** are evaluated for **encryption at rest** with **AWS KMS**. The finding highlights vaults without a configured KMS key protecting stored recovery points.',
        "service": 'backup',
        "recommendation": 'Encrypt every backup vault with **customer-managed KMS keys** (`CMK`). Enforce **least privilege** in key policies, enable rotation, and separate key admins from backup operators. Add **defense-in-depth** with vault lock and logging. *For copies*, ensure destination vaults use appropriate KMS keys.'
    },
    'backup_vaults_exist': {
        "title": 'At least one AWS Backup vault exists',
        "severity": 'Low',
        "description": '**AWS Backup** in the account/region includes at least one **backup vault** that stores and organizes recovery points for use by backup plans and copies.',
        "service": 'backup',
        "recommendation": 'Create and maintain a **backup vault** in each required region. Enforce **least privilege** access, encrypt with **KMS CMKs**, and enable **Vault Lock** to prevent tampering. Use lifecycle rules and cross-region/cross-account copies, and regularly test restores for **defense in depth**.'
    },
    'bedrock_agent_guardrail_enabled': {
        "title": 'Ensure that Guardrails are enabled for Amazon Bedrock agent sessions.',
        "severity": 'High',
        "description": 'This check ensures that Guardrails are enabled to protect Amazon Bedrock agent sessions. Guardrails help mitigate security risks by filtering and blocking harmful or sensitive content during interactions with AI models.',
        "service": 'bedrock',
        "recommendation": 'Enable Guardrails for Amazon Bedrock agent sessions to protect against harmful inputs and outputs during interactions.'
    },
    'bedrock_api_key_no_administrative_privileges': {
        "title": 'Ensure Amazon Bedrock API keys do not have administrative privileges or privilege escalation',
        "severity": 'High',
        "description": 'Ensure that Amazon Bedrock API keys do not have administrative privileges or privilege escalation capabilities. API keys with administrative privileges can perform any action on any resource in your AWS environment, while privilege escalation allows users to grant themselves additional permissions, both posing significant security risks.',
        "service": 'bedrock',
        "recommendation": 'Apply the principle of least privilege to Amazon Bedrock API keys. Instead of granting administrative privileges or privilege escalation capabilities, assign only the permissions necessary for specific tasks. Create custom IAM policies with minimal permissions based on the principle of least privilege. Regularly review and audit API key permissions to ensure they cannot be used for privilege escalation.'
    },
    'bedrock_api_key_no_long_term_credentials': {
        "title": 'Ensure Amazon Bedrock API keys are not long-term credentials',
        "severity": 'High',
        "description": 'Ensure that Amazon Bedrock API keys have expiration dates set to prevent long-term credential exposure. Long-term credentials pose a significant security risk as they remain valid indefinitely and can be used for unauthorized access if compromised.',
        "service": 'bedrock',
        "recommendation": 'Delete the long-term API keys for Amazon Bedrock. Instead, use temporary credentials, IAM roles, or create new API keys with appropriate expiration dates. Implement a credential rotation policy to ensure all API keys have reasonable expiration periods. Consider using AWS STS for temporary credentials when possible.'
    },
    'bedrock_guardrail_prompt_attack_filter_enabled': {
        "title": 'Configure Prompt Attack Filter with the highest strength for Amazon Bedrock Guardrails.',
        "severity": 'High',
        "description": 'Ensure that prompt attack filter strength is set to HIGH for Amazon Bedrock guardrails to mitigate prompt injection and bypass techniques.',
        "service": 'bedrock',
        "recommendation": 'Set the prompt attack filter strength to HIGH for Amazon Bedrock guardrails to prevent prompt injection attacks and ensure robust protection against content manipulation.'
    },
    'bedrock_guardrail_sensitive_information_filter_enabled': {
        "title": 'Configure Sensitive Information Filters for Amazon Bedrock Guardrails.',
        "severity": 'High',
        "description": 'Ensure that sensitive information filters are enabled for Amazon Bedrock guardrails to prevent the leakage of sensitive data such as personally identifiable information (PII), financial data, or confidential corporate information.',
        "service": 'bedrock',
        "recommendation": 'Enable sensitive information filters for Amazon Bedrock guardrails to prevent the exposure of sensitive or confidential information.'
    },
    'bedrock_model_invocation_logging_enabled': {
        "title": 'Ensure that model invocation logging is enabled for Amazon Bedrock.',
        "severity": 'Medium',
        "description": 'Ensure that model invocation logging is enabled for Amazon Bedrock service in order to collect metadata, requests, and responses for all model invocations in your AWS cloud account.',
        "service": 'bedrock',
        "recommendation": 'Enable model invocation logging for Amazon Bedrock service in order to collect metadata, requests, and responses for all model invocations in your AWS cloud account.'
    },
    'bedrock_model_invocation_logs_encryption_enabled': {
        "title": 'Ensure that Amazon Bedrock model invocation logs are encrypted with KMS.',
        "severity": 'High',
        "description": 'Ensure that Amazon Bedrock model invocation logs are encrypted using AWS KMS to protect sensitive data in the request and response logs for all model invocations.',
        "service": 'bedrock',
        "recommendation": 'Ensure that model invocation logs for Amazon Bedrock are encrypted using AWS KMS to prevent unauthorized access to sensitive log data.'
    },
    'cloudformation_stack_cdktoolkit_bootstrap_version': {
        "title": 'CDKToolkit CloudFormation stack has Bootstrap version 21 or higher',
        "severity": 'High',
        "description": "**CloudFormation CDKToolkit** stack's `BootstrapVersion` is compared to a recommended minimum (default `21`). A lower value indicates the environment uses legacy bootstrap resources and IAM roles from older templates.",
        "service": 'cloudformation',
        "recommendation": 'Standardize on the modern bootstrap at or above the recommended version (e.g., `>= 21`) in every account and Region.\n\nApply **least privilege** to bootstrap roles, limit trusted accounts, enable termination protection, and periodically review for version drift to strengthen **defense in depth**.'
    },
    'cloudformation_stack_outputs_find_secrets': {
        "title": 'CloudFormation stack outputs do not contain secrets',
        "severity": 'Critical',
        "description": '**CloudFormation stack Outputs** are analyzed for hardcoded secrets-passwords, API keys, tokens-using pattern-based detection across output values. A finding indicates potential secret strings present within `Outputs` of the template or stack.',
        "service": 'cloudformation',
        "recommendation": 'Remove secrets from `Outputs`. Store credentials in **Secrets Manager** or **Parameter Store** and reference them via dynamic references; set `NoEcho` for sensitive parameters. Apply **least privilege** to view stack metadata, avoid exporting sensitive values, and add automated IaC secret scanning for **defense in depth**.'
    },
    'cloudformation_stacks_termination_protection_enabled': {
        "title": 'CloudFormation stack has termination protection enabled',
        "severity": 'Medium',
        "description": '**AWS CloudFormation root stacks** are evaluated for **termination protection**. The detection identifies whether `termination protection` is enabled to block stack deletions on non-nested stacks.',
        "service": 'cloudformation',
        "recommendation": 'Enable **termination protection** on root stacks for critical workloads. Enforce **least privilege** on who can alter this setting or delete stacks, require **change review** via change sets, and apply **stack policies** plus `DeletionPolicy: Retain` for data stores for defense in depth.'
    },
    'cloudfront_distributions_custom_ssl_certificate': {
        "title": 'CloudFront distribution uses a custom SSL/TLS certificate',
        "severity": 'Medium',
        "description": 'CloudFront distributions are configured with a **custom SSL/TLS certificate** rather than the default `*.cloudfront.net` certificate for viewer connections.',
        "service": 'cloudfront',
        "recommendation": '- Use a **custom SSL/TLS certificate** covering your domains and configure aliases.\n- Enforce modern TLS policy, **SNI**, and **HSTS**; disable legacy protocols.\n- Apply **least privilege** to certificate lifecycle and rotate/monitor keys.'
    },
    'cloudfront_distributions_default_root_object': {
        "title": 'CloudFront distribution has a default root object configured',
        "severity": 'High',
        "description": 'CloudFront distributions are evaluated for a configured **default root object** that maps `/` requests to a specific file such as `index.html`, rather than forwarding root requests directly to the origin.',
        "service": 'cloudfront',
        "recommendation": 'Set a **default root object** that returns a safe landing page (e.g., `index.html`). Apply **defense in depth**: restrict direct origin access, define explicit error pages, and standardize redirects. Test root and subdirectory requests for predictable responses. Align origin permissions with **least privilege**.'
    },
    'cloudfront_distributions_field_level_encryption_enabled': {
        "title": 'CloudFront distribution has Field Level Encryption enabled',
        "severity": 'Low',
        "description": 'CloudFront distributions have the default cache behavior associated with **Field-Level Encryption** via `field_level_encryption_id`, targeting specified request fields for edge encryption.',
        "service": 'cloudfront',
        "recommendation": 'Enable **Field-Level Encryption** for sensitive request fields and bind it to relevant cache behaviors. Apply **least privilege** to decryption keys, rotate and monitor keys, and separate duties. As **defense in depth**, minimize data collection, avoid logging secrets, require HTTPS end-to-end, and validate inputs.'
    },
    'cloudfront_distributions_geo_restrictions_enabled': {
        "title": 'CloudFront distribution has Geo restrictions enabled',
        "severity": 'Low',
        "description": '**CloudFront distributions** have **geographic restrictions** configured to limit access by country using an allowlist or blocklist (`RestrictionType` not `none`).',
        "service": 'cloudfront',
        "recommendation": 'Apply **least privilege** to distribution scope: enable geo restrictions with a country **allowlist** where feasible, or maintain a precise blocklist aligned to legal, licensing, and threat models.\n\nLayer **defense in depth**: use WAF/bot controls, signed URLs or cookies, and monitoring to detect abuse and configuration drift.'
    },
    'cloudfront_distributions_https_enabled': {
        "title": 'CloudFront distribution has viewer protocol policy set to HTTPS only or redirect to HTTPS',
        "severity": 'Medium',
        "description": 'CloudFront distributions require viewer connections over **HTTPS** when the default cache behavior `viewer_protocol_policy` is `https-only` or `redirect-to-https`. Configurations that use `allow-all` permit HTTP.',
        "service": 'cloudfront',
        "recommendation": 'Enforce **HTTPS-only** access for viewers by setting `viewer_protocol_policy` to `https-only` or `redirect-to-https`; avoid `allow-all`. Extend encryption end-to-end to origins, enable **HSTS**, prefer modern TLS and ciphers, and mark cookies `Secure`. This supports **defense in depth** and prevents downgrade.'
    },
    'cloudfront_distributions_https_sni_enabled': {
        "title": 'CloudFront distribution serves HTTPS requests using SNI',
        "severity": 'Low',
        "description": '**CloudFront distributions** that use **custom SSL/TLS certificates** are configured to serve **HTTPS** using **Server Name Indication** (`ssl_support_method: sni-only`). It evaluates SNI use rather than dedicated IP during the TLS handshake.',
        "service": 'cloudfront',
        "recommendation": 'Use **SNI** (`sni-only`) for **HTTPS** with custom certificates; avoid dedicated IP unless a critical, non-SNI client requires it. Document and periodically review exceptions, plan client upgrades, and adopt the latest **TLS security policy** to standardize secure, modern configurations.'
    },
    'cloudfront_distributions_logging_enabled': {
        "title": 'CloudFront distribution has logging enabled',
        "severity": 'Medium',
        "description": '**CloudFront distributions** record viewer requests using either **standard access logs** or an attached **real-time log configuration**.\n\nThe finding evaluates whether logging is configured so request metadata is captured for each distribution.',
        "service": 'cloudfront',
        "recommendation": 'Enable **standard access logs** or **real-time logs** for all distributions.\n\nApply **least privilege** to log storage, enforce retention and immutability, and centralize ingestion with alerts.\n\nUse **defense-in-depth**: correlate with WAF metrics, sample real-time when needed, and audit new distributions for logging.'
    },
    'cloudfront_distributions_multiple_origin_failover_configured': {
        "title": 'CloudFront distribution has origin failover configured with at least two origins',
        "severity": 'Low',
        "description": '**CloudFront distributions** are evaluated for an **origin group** configured with at least `2` origins to support automatic origin failover.',
        "service": 'cloudfront',
        "recommendation": 'Enable **origin failover** by defining an origin group with primary and secondary origins. Distribute origins across independent zones or providers, set clear failover criteria (e.g., HTTP codes/timeouts), monitor health, and routinely test failover. Align with **resilience** and **defense-in-depth** to protect availability.'
    },
    'cloudfront_distributions_origin_traffic_encrypted': {
        "title": 'CloudFront distribution encrypts traffic to custom origins',
        "severity": 'Medium',
        "description": '**CloudFront distributions** are evaluated for **TLS to origins**. The check ensures custom origins use `origin_protocol_policy`=`https-only`, or `match-viewer` only when the viewer protocol policy disallows HTTP. For S3 origins, it inspects the viewer protocol policy and flags `allow-all` as permitting non-encrypted paths.',
        "service": 'cloudfront',
        "recommendation": 'Enforce end-to-end HTTPS. Set `origin_protocol_policy` to `https-only` and viewer policy to `https-only` or `redirect-to-https`. Use trusted certificates and modern TLS (`TLSv1.2+`), disabling weak protocols. Apply **least privilege** and **defense in depth** by restricting direct origin access and preferring private connectivity.'
    },
    'cloudfront_distributions_s3_origin_access_control': {
        "title": 'CloudFront distribution uses Origin Access Control (OAC) for all S3 origins',
        "severity": 'Medium',
        "description": '**CloudFront distributions** with **Amazon S3 origins** are expected to use **Origin Access Control** (`OAC`) on each S3 origin.\n\nThe evaluation inspects distributions that include `s3_origin_config` and identifies S3 origins that lack an associated OAC.',
        "service": 'cloudfront',
        "recommendation": 'Enable **Origin Access Control** for all S3 origins and keep buckets non-public.\n\nApply **least privilege**: scope bucket and key permissions to CloudFront and the intended distribution. Ensure origin requests are signed, migrate from legacy OAI, and use **defense in depth** with WAF and monitoring to protect and observe access.'
    },
    'cloudfront_distributions_s3_origin_non_existent_bucket': {
        "title": 'CloudFront distribution S3 origins reference existing buckets',
        "severity": 'High',
        "description": '**CloudFront distributions** with `S3OriginConfig` should reference existing **S3 bucket origins** (excluding static website hosting).\n\nIdentifies origins where the configured bucket name does not exist.',
        "service": 'cloudfront',
        "recommendation": 'Ensure origins reference valid, owned buckets; delete or update stale references. Enforce **origin access control** (or OAI) and tight bucket policies so only the distribution can access objects. Apply **least privilege**, manage bucket names, and monitor origin health to prevent misrouting.'
    },
    'cloudfront_distributions_using_deprecated_ssl_protocols': {
        "title": 'CloudFront distribution does not use SSLv3, TLSv1, or TLSv1.1 for origin connections',
        "severity": 'Low',
        "description": 'CloudFront distributions have origins whose `OriginSslProtocols` allow **deprecated SSL/TLS versions** (`SSLv3`, `TLSv1`, `TLSv1.1`) for CloudFront-to-origin HTTPS connections.',
        "service": 'cloudfront',
        "recommendation": 'Enforce **TLS 1.2+** for CloudFront-to-origin traffic. Remove `SSLv3`, `TLSv1`, `TLSv1.1` from allowed protocols and prefer modern cipher suites. Verify origin compatibility, update certificates and libraries, and periodically review policies as part of **defense in depth** and **least privilege**.'
    },
    'cloudfront_distributions_using_waf': {
        "title": 'CloudFront distribution uses an AWS WAF web ACL',
        "severity": 'Medium',
        "description": '**CloudFront distributions** are assessed for an associated **AWS WAF** web ACL that inspects and filters HTTP/S requests at the edge.\n\nThe finding highlights distributions without this web ACL association.',
        "service": 'cloudfront',
        "recommendation": 'Associate each distribution with an **AWS WAF web ACL** and apply defense-in-depth:\n- Use managed rule groups and rate limits\n- Add IP/geo and bot controls as needed\n- Enable logging, test new rules in `count` mode, and tune\n- Monitor metrics and update rules\n\nAlign controls with **least privilege** for requests.'
    },
    'cloudtrail_bucket_requires_mfa_delete': {
        "title": 'CloudTrail trail S3 bucket has MFA delete enabled',
        "severity": 'Medium',
        "description": '**CloudTrail log buckets** for actively logging trails are evaluated for **MFA Delete** on the associated S3 bucket. The assessment determines whether `MFA Delete` is configured on the in-account log bucket; *if the bucket resides in another account, its configuration should be verified separately*.',
        "service": 'cloudtrail',
        "recommendation": 'Enable `MFA Delete` on the CloudTrail log bucket with versioning enabled. Enforce **least privilege** so only tightly controlled identities can delete or alter logs, and require MFA for such actions. Apply **defense in depth** using a dedicated logging account and log file integrity validation.'
    },
    'cloudtrail_cloudwatch_logging_enabled': {
        "title": 'CloudTrail trail has delivered logs to CloudWatch Logs in the last 24 hours',
        "severity": 'Low',
        "description": '**CloudTrail trails** are configured to send events to **CloudWatch Logs**, and show recent delivery within the last `24h`. Trails without integration or without recent CloudWatch delivery are identified, across single-Region and multi-Region trails.',
        "service": 'cloudtrail',
        "recommendation": 'Integrate every trail with **CloudWatch Logs** and maintain continuous, near-real-time delivery. Enforce **least privilege** on the delivery role, prefer **multi-Region** coverage, and implement **metric filters and alerts** for sensitive actions. Centralize retention to support **defense in depth**.'
    },
    'cloudtrail_insights_exist': {
        "title": 'CloudTrail trail has Insights enabled',
        "severity": 'Low',
        "description": '**CloudTrail trails** that are logging are evaluated for **Insights** via `insight selectors`, which enable anomaly detection on management-event patterns (API call and error rates). The finding pinpoints logging trails where these selectors are missing.',
        "service": 'cloudtrail',
        "recommendation": 'Enable **CloudTrail Insights** on all logging trails (ideally all-Region or organization trails). Activate both `ApiCallRateInsight` and `ApiErrorRateInsight`. Integrate alerts with monitoring and review anomalies regularly. Apply **defense in depth** and least privilege to reduce potential blast radius.'
    },
    'cloudtrail_kms_encryption_enabled': {
        "title": 'CloudTrail trail logs are encrypted at rest with a KMS key',
        "severity": 'Medium',
        "description": '**AWS CloudTrail trails** are evaluated for use of **SSE-KMS** with a customer-managed KMS key to encrypt delivered log files at rest in S3. Trails without a configured KMS key are identified. *Applies to single-Region and multi-Region trails.*',
        "service": 'cloudtrail',
        "recommendation": 'Enable **SSE-KMS** on every trail using a **customer-managed KMS key**. Apply **least privilege** so only authorized roles can `Decrypt`, and enforce **separation of duties** between key admins and log readers. Rotate keys and monitor key usage to provide **defense in depth** for CloudTrail data.'
    },
    'cloudtrail_log_file_validation_enabled': {
        "title": 'CloudTrail trail has log file validation enabled',
        "severity": 'Medium',
        "description": '**AWS CloudTrail trails** are evaluated for **log file integrity validation** being enabled (`LogFileValidationEnabled`).\n\nWhen enabled, CloudTrail generates signed digest files to verify that S3-delivered log files remain unchanged.',
        "service": 'cloudtrail',
        "recommendation": 'Enable **log file integrity validation** on all trails (`LogFileValidationEnabled=true`).\n\nEnforce **least privilege** on the logs bucket, retain and protect digest files (e.g., S3 Object Lock/MFA Delete), and monitor validation results to support **defense in depth**.'
    },
    'cloudtrail_logs_s3_bucket_access_logging_enabled': {
        "title": 'CloudTrail trail destination S3 bucket has access logging enabled',
        "severity": 'Medium',
        "description": 'CloudTrail trails deliver logs to an S3 bucket; this evaluates whether that bucket has **S3 server access logging** enabled to record requests against it.\n\n*If the destination bucket is outside the account or audit scope, a manual review is indicated.*',
        "service": 'cloudtrail',
        "recommendation": 'Enable **S3 server access logging** on the CloudTrail logs bucket and write logs to a separate, tightly controlled bucket. Apply **least privilege**, enable **versioning**, and consider **Object Lock** to deter tampering. Centralize monitoring to support defense-in-depth and rapid investigation.'
    },
    'cloudtrail_logs_s3_bucket_is_not_publicly_accessible': {
        "title": 'CloudTrail trail S3 bucket is not publicly accessible',
        "severity": 'Critical',
        "description": 'CloudTrail log destination **S3 buckets** are inspected for ACL grants that expose data to the public `AllUsers` group.\n\nBuckets hosted in other accounts are flagged for out-of-scope review.',
        "service": 'cloudtrail',
        "recommendation": 'Apply **least privilege** to the log bucket:\n- Enable S3 `Block Public Access` (account and bucket)\n- Remove `AllUsers`/`AuthenticatedUsers` ACLs; avoid wildcard principals\n- Permit only CloudTrail and constrain with `aws:SourceArn`\n\nUse a dedicated private bucket and monitor for permission changes.'
    },
    'cloudtrail_multi_region_enabled': {
        "title": 'Region has at least one CloudTrail trail logging',
        "severity": 'High',
        "description": '**AWS CloudTrail** has at least one trail with `logging` enabled in every region. A **multi-region trail** or a regional trail counts for coverage in that region.',
        "service": 'cloudtrail',
        "recommendation": 'Use a **multi-region CloudTrail trail** or per-region trails so `logging` is active in every region, including unused ones.\n\nCentralize logs, enforce **least privilege** to log stores, and add **defense-in-depth** with encryption, integrity validation, and retention. Continuously monitor trail health to catch gaps.'
    },
    'cloudtrail_multi_region_enabled_logging_management_events': {
        "title": 'CloudTrail trail logs management events for read and write operations',
        "severity": 'Low',
        "description": '**CloudTrail trails** record **management events** (`read` and `write`) in every AWS region and are actively logging, using a multi-region trail or per-region coverage.',
        "service": 'cloudtrail',
        "recommendation": 'Enable a **multi-region CloudTrail** that logs **management events** for `read` and `write` in all regions.\n\nCentralize logs in a separate, locked-down account; apply **least privilege**, encryption, retention, and integrity validation; and protect trails and storage with tamper-evident, deny-delete controls for **defense-in-depth**.'
    },
    'cloudtrail_s3_dataevents_read_enabled': {
        "title": 'CloudTrail trail records S3 object-level read events for all S3 buckets',
        "severity": 'Low',
        "description": '**CloudTrail trails** log **S3 object-level read data events** for all buckets, capturing object access (for example `GetObject`) via selectors targeting `AWS::S3::Object`',
        "service": 'cloudtrail',
        "recommendation": 'Enable CloudTrail **data events** for S3 objects with `ReadOnly` (or `All`) across all current and future buckets. Use a multi-Region trail, centralize logs in an encrypted bucket with lifecycle retention, and integrate monitoring/alerts to support **defense in depth** and accountable access.'
    },
    'cloudtrail_s3_dataevents_write_enabled': {
        "title": 'CloudTrail trail records all S3 object-level API operations for all buckets',
        "severity": 'Low',
        "description": '**CloudTrail trails** include **S3 object-level data events** for **write (or all) operations** across **all current and future buckets**, via classic or advanced selectors. This records actions like `PutObject`, `DeleteObject`, and multipart uploads at the object level.',
        "service": 'cloudtrail',
        "recommendation": 'Enable **CloudTrail S3 data events** for object-level **write** (and *optionally* read) across all buckets on a multi-Region trail. Apply **least privilege** to log storage, set **lifecycle** retention, and integrate alerts. Use **advanced selectors** to target sensitive buckets/operations for cost control and **defense in depth**.'
    },
    'cloudtrail_threat_detection_enumeration': {
        "title": 'CloudTrail logs show no potential enumeration activity',
        "severity": 'Critical',
        "description": '**CloudTrail activity** is analyzed for AWS identities executing a broad mix of discovery APIs like `List*`, `Describe*`, and `Get*` within a recent time window.\n\nAn identity exceeding a configurable ratio of these actions indicates potential enumeration behavior by that principal.',
        "service": 'cloudtrail',
        "recommendation": 'Apply **least privilege** to limit `List*`/`Describe*`/`Get*` to necessary resources and roles; use **separation of duties**.\n- Enforce MFA and short-lived sessions\n- Use **SCPs** to curb unnecessary discovery\n- Baseline expected reads and alert on spikes as **defense in depth**'
    },
    'cloudtrail_threat_detection_llm_jacking': {
        "title": 'No potential LLM jacking activity detected in CloudTrail',
        "severity": 'Critical',
        "description": "**CloudTrail Bedrock activity** is analyzed per identity for a high diversity of LLM-related API calls (e.g., `InvokeModel`, `InvokeModelWithResponseStream`, `GetFoundationModelAvailability`). *If an identity's share of these actions exceeds a configured threshold over a recent window*, it is surfaced as potential **LLM-jacking** behavior.",
        "service": 'cloudtrail',
        "recommendation": 'Apply **least privilege** to Bedrock; restrict `Invoke*` only to required roles and deny broadly via **SCPs** where unused. Enforce **MFA** and short-lived creds; rotate/remove exposed keys. Enable **model invocation logging** and budgets/quotas. Continuously monitor for Bedrock enumeration plus invoke bursts. Use **defense in depth** across identities and networks.'
    },
    'cloudtrail_threat_detection_privilege_escalation': {
        "title": 'No potential privilege escalation activity detected in CloudTrail',
        "severity": 'Critical',
        "description": '**CloudTrail** activity is analyzed for **identities** executing high-risk actions linked to **privilege escalation** (e.g., `Attach*Policy`, `PassRole`, `AssumeRole`, `CreateAccessKey`). Identities exceeding a configurable share of such events within a *recent time window* are highlighted for investigation.',
        "service": 'cloudtrail',
        "recommendation": 'Apply **least privilege** and **defense in depth**:\n- Restrict `PassRole`, `Attach*Policy`, `UpdateAssumeRolePolicy`, `CreateAccessKey`\n- Enforce permission boundaries and SCPs\n- Require MFA and change approvals\n- Use multi-Region CloudTrail, immutable retention, and alerting on anomalous sequences'
    },
    'cloudwatch_alarm_actions_alarm_state_configured': {
        "title": 'CloudWatch metric alarm has actions configured for the ALARM state',
        "severity": 'High',
        "description": 'Amazon CloudWatch metric alarms are evaluated for **actions** configured for the `ALARM` state. The finding flags alarms that have no action to execute when their monitored metric crosses its threshold.',
        "service": 'cloudwatch',
        "recommendation": 'Assign at least one **ALARM-state action** per alarm (e.g., notify via SNS or run automated remediation with Lambda/SSM). Keep actions enabled, apply **least privilege** to targets, and regularly test. *For critical metrics*, add redundant paths (EventBridge) for **defense in depth**.'
    },
    'cloudwatch_alarm_actions_enabled': {
        "title": 'CloudWatch metric alarm has actions enabled',
        "severity": 'High',
        "description": '**CloudWatch metric alarms** are evaluated for **alarm actions** activation (`actions_enabled: true`), enabling state changes to invoke configured notifications or automated responses.',
        "service": 'cloudwatch',
        "recommendation": 'Enable `actions_enabled` on critical alarms and attach least-privilege actions (SNS, automation) for ALARM and recovery states. Use redundant targets, regularly test notifications, and integrate with incident response. Apply **defense in depth** with complementary detections to ensure timely, reliable alerting.'
    },
    'cloudwatch_changes_to_network_acls_alarm_configured': {
        "title": 'CloudWatch log metric filter and alarm exist for Network ACL (NACL) change events',
        "severity": 'Medium',
        "description": 'CloudTrail records for **Network ACL changes** are matched by a CloudWatch Logs metric filter with an associated alarm for events like `CreateNetworkAcl`, `CreateNetworkAclEntry`, `DeleteNetworkAcl`, `DeleteNetworkAclEntry`, `ReplaceNetworkAclEntry`, and `ReplaceNetworkAclAssociation`.',
        "service": 'cloudwatch',
        "recommendation": 'Implement a CloudWatch Logs metric filter and alarm for NACL change events from CloudTrail and route alerts to responders. Enforce **least privilege** on NACL management, require **change control**, and use **defense in depth** with configuration monitoring and flow logs to validate and monitor network posture.'
    },
    'cloudwatch_changes_to_network_gateways_alarm_configured': {
        "title": 'CloudWatch Logs metric filter and alarm exist for changes to network gateways',
        "severity": 'Medium',
        "description": 'CloudWatch log metric filters and alarms for **network gateway changes** are identified by matching CloudTrail events such as `CreateCustomerGateway`, `DeleteCustomerGateway`, `AttachInternetGateway`, `CreateInternetGateway`, `DeleteInternetGateway`, and `DetachInternetGateway` in log groups that receive trail logs.',
        "service": 'cloudwatch',
        "recommendation": 'Send CloudTrail to CloudWatch Logs and create a metric filter for the listed gateway events with an alarm that notifies responders. Enforce **least privilege** for gateway modifications, require change approvals, and route alerts to monitored channels as part of **defense in depth**.'
    },
    'cloudwatch_changes_to_network_route_tables_alarm_configured': {
        "title": 'Account monitors VPC route table changes with a CloudWatch Logs metric filter and alarm',
        "severity": 'Medium',
        "description": '**VPC route table changes** are captured from **CloudTrail logs** by a **CloudWatch Logs metric filter** with an associated **alarm** for events like `CreateRoute`, `CreateRouteTable`, `ReplaceRoute`, `ReplaceRouteTableAssociation`, `DeleteRoute`, `DeleteRouteTable`, and `DisassociateRouteTable`.',
        "service": 'cloudwatch',
        "recommendation": 'Implement a **CloudWatch Logs metric filter and alarm** on CloudTrail for these route table events and notify responders. Enforce **least privilege** for route modifications, require **change control**, and apply **defense in depth** with VPC Flow Logs and guardrails to prevent and quickly contain unsafe routing changes.'
    },
    'cloudwatch_changes_to_vpcs_alarm_configured': {
        "title": 'AWS account has a CloudWatch Logs metric filter and alarm for VPC changes',
        "severity": 'Medium',
        "description": '**CloudTrail events** for **VPC configuration changes** are captured in CloudWatch Logs with a metric filter and an associated alarm. The filter targets actions like `CreateVpc`, `DeleteVpc`, `ModifyVpcAttribute`, and VPC peering operations to surface when network topology is altered.',
        "service": 'cloudwatch',
        "recommendation": 'Create a CloudWatch Logs metric filter and alarm on CloudTrail for critical **VPC change events**, and notify responders. Apply **least privilege** to network changes, require change approvals, and use **defense in depth** (segmentation, route controls) to prevent and contain unauthorized modifications.'
    },
    'cloudwatch_cross_account_sharing_disabled': {
        "title": 'CloudWatch does not allow cross-account sharing',
        "severity": 'Medium',
        "description": '**Amazon CloudWatch** cross-account sharing via the `CloudWatch-CrossAccountSharingRole` allows other AWS accounts to view your metrics, dashboards, and alarms. The presence of this role indicates that sharing is active.',
        "service": 'cloudwatch',
        "recommendation": 'Disable **cross-account sharing** unless strictly required. If needed, restrict access to specific trusted accounts, scope read-only permissions to only necessary resources, and use a dedicated monitoring account. Apply **least privilege** and **separation of duties**, and regularly audit role trust and access patterns.'
    },
    'cloudwatch_log_group_kms_encryption_enabled': {
        "title": 'CloudWatch log group is encrypted with an AWS KMS key',
        "severity": 'Medium',
        "description": '**CloudWatch log groups** are assessed for **at-rest encryption** by checking if an **AWS KMS key** is associated with the log group via `kmsKeyId`.',
        "service": 'cloudwatch',
        "recommendation": 'Associate each log group with a **customer-managed KMS key** via `kmsKeyId`.\n- Enforce **least privilege** in key and IAM policies, granting `kms:Decrypt` only to required principals\n- Enable rotation and monitor key usage\n- Separate keys by app/tenant to support **defense in depth** and rapid revocation'
    },
    'cloudwatch_log_group_no_secrets_in_logs': {
        "title": 'CloudWatch log group contains no secrets in its log events',
        "severity": 'Medium',
        "description": '**CloudWatch Logs** log groups are analyzed for potential **secrets** embedded in log events across their streams. Detection flags patterns resembling credentials (API keys, passwords, tokens, keys) and reports the secret types and where they appear within the log group.',
        "service": 'cloudwatch',
        "recommendation": 'Avoid logging **secrets** via application sanitization and data minimization. Apply CloudWatch data protection policies to audit and mask sensitive patterns. Enforce *least privilege* for log readers and restrict `logs:Unmask`. Rotate exposed keys, reduce retention, and monitor findings to validate controls.'
    },
    'cloudwatch_log_group_not_publicly_accessible': {
        "title": 'CloudWatch Log Group is not publicly accessible',
        "severity": 'High',
        "description": '**CloudWatch Log Groups** with resource policies that grant access to any principal are identified. Statements using `Principal:"*"` or wildcard `Resource` that reference a log group ARN indicate that the log group is exposed through a public policy.',
        "service": 'cloudwatch',
        "recommendation": 'Remove public access from log group resource policies. Replace `Principal:"*"` and `Resource:"*"` with narrowly scoped principals and specific ARNs. Grant only necessary actions, apply conditions to constrain use, and enforce **least privilege** and **separation of duties** with regular policy reviews.'
    },
    'cloudwatch_log_group_retention_policy_specific_days_enabled': {
        "title": 'CloudWatch log group has a retention policy of at least the configured minimum days or never expires',
        "severity": 'Medium',
        "description": '**CloudWatch Log Groups** are assessed for a retention period at or above the configured threshold (e.g., `365` days) or for being set to **never expire**. Log groups with shorter retention are identified.',
        "service": 'cloudwatch',
        "recommendation": 'Define a minimum retention baseline (e.g., `>=365` days) aligned to legal and investigative needs. Apply it consistently with documented exceptions. Automate enforcement, monitor changes, and restrict who can modify retention under **least privilege** and **defense in depth**.'
    },
    'cloudwatch_log_metric_filter_and_alarm_for_aws_config_configuration_changes_enabled': {
        "title": 'CloudWatch Logs metric filter and alarm exist for AWS Config configuration changes',
        "severity": 'Medium',
        "description": 'CloudTrail logs in **CloudWatch Logs** are inspected for a metric filter and alarm that track **AWS Config configuration changes**, specifically `StopConfigurationRecorder`, `DeleteDeliveryChannel`, `PutDeliveryChannel`, and `PutConfigurationRecorder` events from `config.amazonaws.com`.',
        "service": 'cloudwatch',
        "recommendation": 'Create a **CloudWatch Logs metric filter and alarm** for `config.amazonaws.com` events (`StopConfigurationRecorder`, `DeleteDeliveryChannel`, `PutDeliveryChannel`, `PutConfigurationRecorder`). Route CloudTrail to Logs, notify responders, and enforce **least privilege** and **separation of duties** on Config changes to prevent abuse.'
    },
    'cloudwatch_log_metric_filter_and_alarm_for_cloudtrail_configuration_changes_enabled': {
        "title": 'CloudWatch Logs metric filter and alarm exist for CloudTrail configuration changes',
        "severity": 'Medium',
        "description": '**CloudTrail logs** include a **metric filter** for trail configuration events (`CreateTrail`, `UpdateTrail`, `DeleteTrail`, `StartLogging`, `StopLogging`) with an associated **CloudWatch alarm** to alert on matches.\n\nEvaluates the presence of this filter-and-alarm monitoring.',
        "service": 'cloudwatch',
        "recommendation": 'Implement a **metric filter** for trail configuration events and a linked **alarm** that notifies response channels.\n\nApply **least privilege** and **separation of duties** for trail changes, add **defense in depth** with centralized logging and validation, and regularly test that alerts fire.'
    },
    'cloudwatch_log_metric_filter_authentication_failures': {
        "title": 'Account has a CloudWatch Logs metric filter and alarm for AWS Management Console authentication failures',
        "severity": 'Medium',
        "description": 'CloudWatch Logs metric filter and alarm for **AWS Management Console authentication failures**, sourced from CloudTrail (`eventName=ConsoleLogin`, `errorMessage="Failed authentication"`).\n\nIdentifies whether these failures are converted into a metric and actively monitored by an alarm.',
        "service": 'cloudwatch',
        "recommendation": 'Implement a log metric filter for `ConsoleLogin` failures and attach a **CloudWatch alarm** with actionable notifications. Tune thresholds to reduce noise and route alerts to incident response.\n\nApply **least privilege** and enforce **MFA** to limit impact, and correlate alerts with source IP and user context.'
    },
    'cloudwatch_log_metric_filter_aws_organizations_changes': {
        "title": 'CloudWatch Logs metric filter and alarm exist for AWS Organizations changes',
        "severity": 'Medium',
        "description": '**CloudWatch Logs** metric filters and alarms monitor **AWS Organizations** change events recorded by CloudTrail, including actions like `CreateAccount`, `AttachPolicy`, `MoveAccount`, and `UpdateOrganizationalUnit`.\n\nThe evaluation looks for a filter on the trail log group matching `organizations.amazonaws.com` events and an alarm linked to that metric.',
        "service": 'cloudwatch',
        "recommendation": 'Send CloudTrail events to **CloudWatch Logs**, add a metric filter for `organizations.amazonaws.com` change events, and attach an alarm that notifies responders. Enforce **least privilege** and **separation of duties** for org admins, require MFA and approvals, and regularly test alerts to ensure timely detection and response.'
    },
    'cloudwatch_log_metric_filter_disable_or_scheduled_deletion_of_kms_cmk': {
        "title": 'Account has a CloudWatch log metric filter and alarm for disabling or scheduled deletion of customer-managed KMS keys',
        "severity": 'Medium',
        "description": 'CloudTrail events delivered to CloudWatch are evaluated for a **metric filter and alarm** that monitor **KMS CMK state changes**, specifically `DisableKey` and `ScheduleKeyDeletion` from `kms.amazonaws.com`.',
        "service": 'cloudwatch',
        "recommendation": 'Establish **CloudWatch metric filters and alarms** for `DisableKey` and `ScheduleKeyDeletion` CloudTrail events to enable rapid response.\n- Apply **least privilege** to KMS administration\n- Enforce **change control** and separation of duties\n- Use deletion waiting periods and monitor all regions'
    },
    'cloudwatch_log_metric_filter_for_s3_bucket_policy_changes': {
        "title": 'CloudWatch log metric filter and alarm exist for S3 bucket policy changes',
        "severity": 'Medium',
        "description": '**CloudTrail** logs are assessed for a **CloudWatch metric filter** matching S3 bucket configuration changes (ACL, policy, CORS, lifecycle, replication; e.g., `PutBucketPolicy`, `DeleteBucketPolicy`) and for an associated **CloudWatch alarm**.',
        "service": 'cloudwatch',
        "recommendation": 'Establish and maintain **metric filters** and **alarms** for S3 bucket policy, ACL, CORS, lifecycle, and replication changes. Route alerts to monitored channels and integrate with SIEM. Enforce **least privilege**, require change reviews, and use **defense in depth** to prevent and quickly detect unsafe bucket policy changes.'
    },
    'cloudwatch_log_metric_filter_policy_changes': {
        "title": 'CloudWatch Logs metric filter and alarm exist for IAM policy changes',
        "severity": 'Medium',
        "description": "CloudWatch uses a metric filter and alarm to track **IAM policy changes** recorded by CloudTrail (e.g., `CreatePolicy`, `DeletePolicy`, version changes, inline policy edits, policy attach/detach). This finding reflects whether that filter and an associated alarm are present on the trail's log group.",
        "service": 'cloudwatch',
        "recommendation": 'Create a metric filter for IAM policy create/update/delete and attach/detach events with an **alarm** to notify responders.\n- Enforce **least privilege** and separation of duties for policy changes\n- Require approvals and central logging across Regions/accounts\n- Integrate alerts with incident response'
    },
    'cloudwatch_log_metric_filter_root_usage': {
        "title": 'Account has a CloudWatch Logs metric filter and alarm for root account usage',
        "severity": 'Medium',
        "description": '**CloudTrail** logs in CloudWatch include a metric filter for **root account activity** (`{ $.userIdentity.type = "Root" && $.userIdentity.invokedBy NOT EXISTS && $.eventType != "AwsServiceEvent" }`) and a linked CloudWatch alarm that triggers when the filter matches.',
        "service": 'cloudwatch',
        "recommendation": 'Enable real-time alerts for **root activity** using a log metric filter and a high-priority alarm with notifications.\n\nReduce exposure: enforce **least privilege**, keep root for *break-glass* with MFA, disable root access keys, and route alerts into incident response for **defense in depth**.'
    },
    'cloudwatch_log_metric_filter_security_group_changes': {
        "title": 'CloudWatch Logs metric filter and alarm exist for security group changes',
        "severity": 'Medium',
        "description": '**CloudTrail** events for **security group configuration changes** are monitored using a **CloudWatch Logs metric filter** with an associated **alarm**. The filter targets actions like `AuthorizeSecurityGroupIngress/Egress`, `RevokeSecurityGroupIngress/Egress`, `CreateSecurityGroup`, and `DeleteSecurityGroup` to surface any security group modifications.',
        "service": 'cloudwatch',
        "recommendation": 'Establish real-time alerts for **security group modifications** by sending CloudTrail to CloudWatch, creating metric filters and alarms, and notifying responders.\n- Enforce **least privilege** on SG changes\n- Use change management and tagging\n- Centralize logs, test alarms, and maintain runbooks\n- Layer with NACLs and WAF for **defense in depth**'
    },
    'cloudwatch_log_metric_filter_sign_in_without_mfa': {
        "title": 'CloudWatch log metric filter and alarm exist for Management Console sign-in without MFA',
        "severity": 'Medium',
        "description": '**CloudTrail logs** in CloudWatch are assessed for a metric filter and alarm that detect console logins where `$.eventName = ConsoleLogin` and `$.additionalEventData.MFAUsed != \\"Yes\\"`.\n\nThis reflects whether alerting exists for sign-ins that occur without **MFA**.',
        "service": 'cloudwatch',
        "recommendation": 'Enforce **MFA** for all console-capable identities and maintain alerts for `ConsoleLogin` with `MFAUsed != \\"Yes\\"`.\n\nApply **least privilege**, route alarms to monitored channels, and tune for SSO to reduce noise. Test alarms regularly and review coverage as part of **defense in depth**.'
    },
    'cloudwatch_log_metric_filter_unauthorized_api_calls': {
        "title": 'CloudWatch Logs metric filter and alarm exist for unauthorized API calls',
        "severity": 'Medium',
        "description": '**CloudWatch Logs** for CloudTrail include a metric filter that matches unauthorized API errors (`$.errorCode="*UnauthorizedOperation"` or `$.errorCode="AccessDenied*"`) and a linked alarm that triggers when events match the filter.',
        "service": 'cloudwatch',
        "recommendation": 'Enable real-time **alerting** by adding a CloudWatch Logs metric filter for unauthorized errors (`*UnauthorizedOperation`, `AccessDenied*`) and associating it with an alarm that notifies responders.\n- Enforce **least privilege** to reduce noise\n- Integrate with IR tooling for **defense in depth**'
    },
    'codeartifact_packages_external_public_publishing_disabled': {
        "title": 'Internal CodeArtifact package does not allow publishing versions already present in external public sources',
        "severity": 'Critical',
        "description": '**AWS CodeArtifact packages** with an **internal or unknown origin** are evaluated for their **package origin controls**. The check identifies packages where the `upstream` setting allows ingesting versions from external or upstream repositories.',
        "service": 'codeartifact',
        "recommendation": 'Enforce **Package Origin Controls** so internal packages use `upstream=BLOCK` and only trusted publish paths. Apply **least privilege** with package groups and private namespaces, pin versions, and prefer private endpoints. Add artifact signing and CI isolation, and monitor package events for unexpected source changes.'
    },
    'codebuild_project_logging_enabled': {
        "title": 'CodeBuild project has CloudWatch Logs or S3 logging enabled',
        "severity": 'Medium',
        "description": '**CodeBuild projects** are assessed for **logging configuration** to Amazon **CloudWatch Logs** or **S3**, identifying when at least one destination is `enabled` for build logs and events.',
        "service": 'codebuild',
        "recommendation": 'Enable a log destination for every project-**CloudWatch Logs** or **S3** (preferably both). Enforce **defense in depth**: encrypt logs, set retention, and restrict access on a least-privilege basis. Centralize and monitor logs, alert on anomalies, and avoid sensitive data in output. Use immutable retention to preserve **auditability**.'
    },
    'codebuild_project_no_secrets_in_variables': {
        "title": 'CodeBuild project has no sensitive credentials in plaintext environment variables',
        "severity": 'Critical',
        "description": '**AWS CodeBuild projects** are inspected for **plaintext environment variables** (`PLAINTEXT`) that resemble **secrets** (keys, tokens, passwords).\n\nSuch values indicate sensitive data is stored directly in environment variables instead of being sourced securely.',
        "service": 'codebuild',
        "recommendation": 'Store secrets outside the build and reference them via **AWS Secrets Manager** or **AWS Systems Manager Parameter Store** instead of `PLAINTEXT` variables.\n- Enforce **least privilege** on the build role\n- Rotate secrets; prefer short-lived credentials\n- Avoid logging or exporting secret values and never embed them in artifacts'
    },
    'codebuild_project_not_publicly_accessible': {
        "title": 'CodeBuild project visibility is private',
        "severity": 'High',
        "description": '**AWS CodeBuild project visibility** is assessed to identify projects exposed to the public. Projects with `project_visibility` set to `PUBLIC_READ` (or not `PRIVATE`) allow anyone to access build results, logs, and artifacts.',
        "service": 'codebuild',
        "recommendation": 'Set visibility to `PRIVATE` and share only with trusted principals using narrowly scoped policies. Apply **least privilege** to logs and artifacts, keeping them private. Manage secrets via **Secrets Manager** or **Parameter Store**, avoid printing them, and validate artifacts (e.g., checksums).'
    },
    'codebuild_project_older_90_days': {
        "title": 'CodeBuild project has been invoked in the last 90 days',
        "severity": 'Medium',
        "description": '**AWS CodeBuild projects** are assessed for recent activity using the last build invocation timestamp. Projects not invoked within `90 days` or never built are treated as **inactive**.',
        "service": 'codebuild',
        "recommendation": 'Implement lifecycle management: review projects idle over `90 days`, confirm ownership and need, then delete or archive. Revoke unused webhooks, tokens, and service roles; rotate any secrets. Enforce **least privilege**, tagging, and periodic audits to reduce **attack surface** and keep the build environment tidy and defensible.'
    },
    'codebuild_project_s3_logs_encrypted': {
        "title": 'CodeBuild project S3 logs are encrypted at rest',
        "severity": 'Low',
        "description": '**CodeBuild projects** with **S3 log delivery** are evaluated for **encryption at rest** on their S3 log objects. Only projects that write logs to S3 are in scope.',
        "service": 'codebuild',
        "recommendation": 'Enable encryption at rest for S3 logs on CodeBuild projects. Prefer `SSE-KMS` with customer-managed keys to control access and rotation. Enforce encryption via bucket policy, apply **least privilege** to log access, and monitor access patterns. *If needed*, segregate logs and keep them private.'
    },
    'codebuild_project_source_repo_url_no_sensitive_credentials': {
        "title": 'CodeBuild project source repository URLs do not contain sensitive credentials',
        "severity": 'Critical',
        "description": '**AWS CodeBuild projects** with **Bitbucket sources** are assessed to confirm repository URLs do not embed credentials (for example, `x-token-auth:<token>@` or `user:password@`). The assessment includes both the primary source and all secondary sources.',
        "service": 'codebuild',
        "recommendation": 'Use **OAuth/CodeStar Connections** or store tokens in **Secrets Manager/SSM**, never in the URL. Enforce **least privilege**, scope to needed repos, set short lifetimes, and rotate regularly. Audit configs and logs to remove leaked secrets. *Apply to primary and secondary sources.*'
    },
    'codebuild_project_user_controlled_buildspec': {
        "title": 'CodeBuild project does not use a user-controlled buildspec file',
        "severity": 'Medium',
        "description": 'AWS CodeBuild projects are evaluated for use of a **user-controlled buildspec**, identified when the project references a repository file like `*.yml` or `*.yaml`. Projects using non file-based build instructions are treated as centrally managed.',
        "service": 'codebuild',
        "recommendation": 'Adopt a **centrally managed buildspec** that contributors cannot modify.\n- Enforce protected branches and required reviews for build instructions\n- Apply **least privilege** to the build role and minimize secrets\n- Separate duties for pipeline admins vs code authors\n\nUse vetted, versioned templates for defense in depth.'
    },
    'codebuild_project_uses_allowed_github_organizations': {
        "title": 'CodeBuild project using GitHub uses an allowed GitHub organization',
        "severity": 'High',
        "description": "**CodeBuild projects** sourcing from **GitHub/GitHub Enterprise** with a service role that trusts CodeBuild are evaluated by deriving the repository's organization from its URL and comparing it to an **allowed organizations** list.",
        "service": 'codebuild',
        "recommendation": 'Limit sources to **approved GitHub organizations** via an explicit allowlist. Enforce **least privilege** on the CodeBuild service role and avoid admin rights. Apply **separation of duties** for allowlist changes and add **defense in depth** (branch protections, reviews, monitoring) to prevent workflow abuse.'
    },
    'codebuild_report_group_export_encrypted': {
        "title": 'CodeBuild report group exports to S3 are encrypted at rest',
        "severity": 'Medium',
        "description": '**CodeBuild report groups** with export type `S3` are evaluated to confirm their exported test results are encrypted at rest with a **KMS key**.\n\nReport groups configured with `NO_EXPORT` are out of scope.',
        "service": 'codebuild',
        "recommendation": 'Enable at-rest encryption for report exports using **KMS** (prefer **customer managed keys**).\n\nApply least privilege: restrict key usage to the CodeBuild role and required principals, enable rotation, and audit key usage. Combine with S3 bucket policies for **defense in depth**.'
    },
    'codepipeline_project_repo_private': {
        "title": 'Ensure that CodePipeline projects do not use public GitHub or GitLab repositories as source.',
        "severity": 'Medium',
        "description": 'Ensure that CodePipeline projects do not use public GitHub or GitLab repositories as source.',
        "service": 'codepipeline',
        "recommendation": 'Use private Git repositories for CodePipeline sources and ensure proper authentication is configured using AWS CodeStar Connections. Consider using AWS CodeCommit or other private repository solutions for sensitive code.'
    },
    'cognito_identity_pool_guest_access_disabled': {
        "title": 'Ensure Cognito Identity Pool has guest access disabled',
        "severity": 'Medium',
        "description": "Guest access allows unauthenticated users to access your identity pool. This is useful for public websites that allow users to sign in with a social identity provider, but it can also be a security risk. If you don't need guest access, you should disable it.",
        "service": 'cognito',
        "recommendation": 'Gues access should be disabled for Cognito Identity Pool. To disable guest access, follow the steps in the Amazon Cognito documentation.'
    },
    'cognito_user_pool_advanced_security_enabled': {
        "title": 'Ensure cognito user pools has advanced security enabled with full-function',
        "severity": 'Medium',
        "description": 'Advanced security features for Amazon Cognito User Pools provide additional security for your user pool. These features include compromised credentials protection, phone number verification, and account takeover protection.',
        "service": 'cognito',
        "recommendation": 'To enable advanced security features for an Amazon Cognito User Pool, follow the instructions in the Amazon Cognito documentation.'
    },
    'cognito_user_pool_blocks_compromised_credentials_sign_in_attempts': {
        "title": 'Ensure that advanced security features are enabled for Amazon Cognito User Pools to block sign-in by users with suspected compromised credentials',
        "severity": 'Medium',
        "description": 'Amazon Cognito User Pools can be configured to block sign-in by users with suspected compromised credentials. This feature uses Amazon Cognito advanced security features to detect anomalous sign-in attempts and block them. When enabled, Amazon Cognito User Pools will block sign-in by users with suspected compromised credentials. This helps protect your users from unauthorized access to their accounts.',
        "service": 'cognito',
        "recommendation": 'To enable advanced security features for an Amazon Cognito User Pool, follow the steps below:'
    },
    'cognito_user_pool_blocks_potential_malicious_sign_in_attempts': {
        "title": 'Ensure that your Amazon Cognito user pool blocks potential malicious sign-in attempts',
        "severity": 'Medium',
        "description": 'Amazon Cognito provides adaptive authentication, which helps protect your applications from malicious actors and compromised credentials by evaluating the risk associated with each user login and providing the appropriate level of security to mitigate that risk. Adaptive authentication is a feature of advanced security that you can enable for your user pool. When adaptive authentication is enabled, Amazon Cognito evaluates the risk associated with each user login and provides the appropriate level of security to mitigate that risk. You can configure adaptive authentication to block sign-in attempts that are likely to be malicious.',
        "service": 'cognito',
        "recommendation": 'To enable adaptive authentication with automatic risk response as block sign-in, perform the following actions:'
    },
    'cognito_user_pool_client_prevent_user_existence_errors': {
        "title": 'Amazon Cognito User Pool should prevent user existence errors',
        "severity": 'Medium',
        "description": 'Amazon Cognito User Pool should be configured to prevent user existence errors. This setting prevents user existence errors by requiring the user to enter a username and password to sign in. If the user does not exist, the user will receive an error message.',
        "service": 'cognito',
        "recommendation": 'To prevent user existence errors, you should configure the Amazon Cognito User Pool to require a username and password to sign in. If the user does not exist, the user will receive an error message.'
    },
    'cognito_user_pool_client_token_revocation_enabled': {
        "title": 'Ensure that token revocation is enabled for Amazon Cognito User Pools',
        "severity": 'Medium',
        "description": "Token revocation is a security feature that allows you to revoke tokens and end sessions for users. When you enable token revocation, Amazon Cognito automatically revokes tokens for users who sign out or are deleted. This helps protect your users' data and prevent unauthorized access to your resources.",
        "service": 'cognito',
        "recommendation": 'To enable token revocation for an Amazon Cognito User Pool, use the Amazon Cognito console or the AWS CLI. For more information, see the Amazon Cognito documentation.'
    },
    'cognito_user_pool_deletion_protection_enabled': {
        "title": 'Ensure cognito user pools deletion protection enabled to prevent accidental deletion',
        "severity": 'Medium',
        "description": 'Deletion protection is a feature that allows you to lock a user pool to prevent it from being deleted. When deletion protection is enabled, you cannot delete the user pool. By default, deletion protection is disabled',
        "service": 'cognito',
        "recommendation": 'Deletion protection should be enabled for the user pool to prevent accidental deletion'
    },
    'cognito_user_pool_mfa_enabled': {
        "title": 'Ensure Multi-Factor Authentication (MFA) is enabled for Amazon Cognito User Pools',
        "severity": 'Medium',
        "description": 'Checks whether Multi-Factor Authentication (MFA) is enabled for Amazon Cognito User Pools.',
        "service": 'cognito',
        "recommendation": 'To enable MFA for an Amazon Cognito User Pool, follow the instructions in the Amazon Cognito documentation.'
    },
    'cognito_user_pool_password_policy_lowercase': {
        "title": 'Ensure Cognito User Pool has password policy to require at least one lowercase letter',
        "severity": 'Medium',
        "description": 'User pool password policy should require at least one lowercase letter.',
        "service": 'cognito',
        "recommendation": 'To require at least one lowercase letter in the password, update the password policy for the user pool.'
    },
    'cognito_user_pool_password_policy_minimum_length_14': {
        "title": 'Ensure that the password policy for your user pools require a minimum length of 14 or greater',
        "severity": 'Medium',
        "description": 'User pools allow you to configure a password policy for your user pool to specify complexity requirements for user passwords. The password policy for your user pools should require a minimum length of 14 or greater.',
        "service": 'cognito',
        "recommendation": 'To require a minimum length of 14 or greater for user passwords in your user pools, you can update the password policy for your user pool using the AWS Management Console, AWS CLI, or SDK.'
    },
    'cognito_user_pool_password_policy_number': {
        "title": 'Ensure that the password policy for your user pool requires a number',
        "severity": 'Medium',
        "description": 'Checks whether the password policy for your user pool requires a number.',
        "service": 'cognito',
        "recommendation": 'To require a number in the password policy for your user pool, perform the following actions:'
    },
    'cognito_user_pool_password_policy_symbol': {
        "title": 'Ensure that the password policy for your Amazon Cognito user pool requires at least one symbol.',
        "severity": 'Medium',
        "description": 'Check whether the password policy for your Amazon Cognito user pool requires at least one symbol.',
        "service": 'cognito',
        "recommendation": 'To require at least one symbol in the password policy for your Amazon Cognito user pool, you can use the AWS Management Console or the AWS CLI.'
    },
    'cognito_user_pool_password_policy_uppercase': {
        "title": 'Ensure that the password policy for your user pool requires at least one uppercase letter',
        "severity": 'Medium',
        "description": 'User pools allow you to configure a password policy for your user pool to specify requirements for user passwords. You can require that passwords have a minimum length, contain at least one uppercase letter, and contain at least one number. You can also require that passwords have at least one special character. You can also set the password policy to require that passwords be case-sensitive.',
        "service": 'cognito',
        "recommendation": 'To require that the password policy for your user pool requires at least one uppercase letter, you can use the AWS Management Console or the AWS CLI. For more information, see the documentation on user pool settings and policies.'
    },
    'cognito_user_pool_self_registration_disabled': {
        "title": 'Ensure self registration is disabled for Amazon Cognito User Pools',
        "severity": 'Medium',
        "description": 'Checks whether self registration is disabled for the Amazon Cognito User Pool. Self registration allows users to sign up for an account in the user pool. If self registration is enabled, users can sign up for an account in the user pool without any intervention from the administrator. This can lead to unauthorized access to the application.',
        "service": 'cognito',
        "recommendation": 'To disable self registration for the Amazon Cognito User Pool, perform the following actions:'
    },
    'cognito_user_pool_temporary_password_expiration': {
        "title": 'Ensure that the user pool has a temporary password expiration period of 7 days or less',
        "severity": 'Medium',
        "description": 'Temporary passwords are set by the administrator and are used to allow users to sign in and change their password. Temporary passwords are valid for a limited period of time, after which they expire. Temporary passwords are used when an administrator creates a new user account or resets a user password. The temporary password expiration period is the length of time that the temporary password is valid. The default value is 7 days. You can set the expiration period to a value between 0 and 365 days.',
        "service": 'cognito',
        "recommendation": 'Set the temporary password expiration period to 7 days or less.'
    },
    'cognito_user_pool_waf_acl_attached': {
        "title": 'Ensure that Amazon Cognito User Pool is associated with a WAF Web ACL',
        "severity": 'Medium',
        "description": 'Web ACLs are used to control access to your content. You can use a Web ACL to control who can access your content. You can also use a Web ACL to block requests based on IP address, HTTP headers, HTTP body, URI, or URI query string parameters. You can associate a Web ACL with a Cognito User Pool to control access to your content.',
        "service": 'cognito',
        "recommendation": 'The Web ACL should be associated with the Cognito User Pool. To associate a Web ACL with a Cognito User Pool, use the AWS Management Console.'
    },
    'config_recorder_all_regions_enabled': {
        "title": 'AWS Config recorder is enabled and not in failure state or disabled',
        "severity": 'Medium',
        "description": '**AWS accounts** have **AWS Config recorders** active and healthy in each Region. It identifies Regions with no recorder, a disabled recorder, or a recorder in a failure state.',
        "service": 'config',
        "recommendation": 'Enable **AWS Config** in every Region with continuous recording and maintain healthy recorder status.'
    },
    'config_recorder_using_aws_service_role': {
        "title": 'AWS Config recorder uses the AWSServiceRoleForConfig service-linked role',
        "severity": 'Medium',
        "description": '**AWS Config recorders** are evaluated for use of the service‑linked IAM role `AWSServiceRoleForConfig` linked to `config.amazonaws.com` rather than a custom role.\n\nThe evaluation inspects active recorders and their role ARN to confirm the AWS‑managed service‑linked role is in use.',
        "service": 'config',
        "recommendation": 'Use the AWS‑managed service‑linked role `AWSServiceRoleForConfig` for all recorders to enforce **least privilege** and consistent trust.\n\nAvoid custom roles; restrict who can modify the recorder or role; monitor for drift and ensure recording remains enabled as part of **defense in depth**.'
    },
    'datasync_task_logging_enabled': {
        "title": 'DataSync tasks should have logging enabled',
        "severity": 'High',
        "description": "This control checks if AWS DataSync tasks have logging enabled. The control fails if the task doesn't have the CloudWatchLogGroupArn property defined.",
        "service": 'datasync',
        "recommendation": 'Configure logging for your DataSync tasks to ensure that operational data is captured and available for debugging, monitoring, and auditing purposes.'
    },
    'directconnect_connection_redundancy': {
        "title": 'Direct Connect connections span at least two locations per region',
        "severity": 'Medium',
        "description": '**AWS Direct Connect** connectivity is provisioned with **connection and location redundancy**-multiple connections spread across **at least two distinct Direct Connect locations** in each Region.',
        "service": 'directconnect',
        "recommendation": "Apply **redundancy** and **defense in depth**:\n- Deploy 2 Direct Connect connections across **two distinct locations**\n- Use **dynamic, active/active routing** for automatic failover\n- Ensure **provider/device diversity**\n- Size capacity so one link loss doesn't overload remaining paths\n- Consider a **VPN** as tertiary backup"
    },
    'directconnect_virtual_interface_redundancy': {
        "title": 'Direct Connect gateway or virtual private gateway has at least two virtual interfaces on different Direct Connect connections',
        "severity": 'Medium',
        "description": '**Direct Connect gateways** and **virtual private gateways** are assessed for **interface redundancy**: multiple virtual interfaces (`VIFs`) distributed across more than one **Direct Connect connection**.\n\n*Gateways with only one VIF or with all VIFs on a single connection are identified.*',
        "service": 'directconnect',
        "recommendation": 'Apply connectivity **defense in depth**:\n- Attach at least two `VIFs` per gateway on separate **Direct Connect connections** in distinct locations\n- Prefer active/active dynamic routing and size capacity to survive a link loss\n- *Optionally* add a **VPN/Transit Gateway** path to sustain operations during provider outages'
    },
    'directoryservice_directory_log_forwarding_enabled': {
        "title": 'Directory Service directory has log forwarding to CloudWatch Logs enabled',
        "severity": 'Medium',
        "description": '**AWS Directory Service directories** are configured to forward domain controller security event logs to **CloudWatch Logs** using log subscriptions.\n\nEvaluation identifies directories with or without this forwarding in place.',
        "service": 'directoryservice',
        "recommendation": 'Enable and maintain **log forwarding** to CloudWatch Logs.\n\n- Centralize logs in a protected group with strict access and retention\n- Apply least privilege for delivery roles and readers; prevent tampering (immutability)\n- Alert on high-risk events and aggregate across Regions/accounts for defense in depth'
    },
    'directoryservice_directory_monitor_notifications': {
        "title": 'Directory Service directory has SNS notifications enabled',
        "severity": 'Medium',
        "description": '**AWS Directory Service** directories are associated with **Amazon SNS topics** to send status change notifications (e.g., `Active`  `Impaired`).\n\nThe evaluation looks for directories that have SNS event topics configured for monitoring alerts.',
        "service": 'directoryservice',
        "recommendation": 'Configure **AWS Directory Service** to publish directory status changes to an **SNS topic**, and subscribe your operations channels for timely alerts.\n\nApply **least privilege** on topic permissions, integrate alerts with incident response, and use **defense in depth** by pairing notifications with logs and dashboards.'
    },
    'directoryservice_directory_snapshots_limit': {
        "title": 'Directory Service directory has adequate remaining manual snapshot quota',
        "severity": 'Low',
        "description": "**AWS Directory Service** directories with **manual snapshot capacity** fully consumed or nearly exhausted, based on current snapshot count relative to the directory's maximum allowed.",
        "service": 'directoryservice',
        "recommendation": 'Adopt a **snapshot lifecycle policy**: rotate/expire old manual snapshots after verifying restores, and alert on low headroom. Prefer **automated backups** for cadence and retention. Enforce **least privilege** for snapshot creation. Design operations within the *hard per-directory cap* to prevent capacity exhaustion.'
    },
    'directoryservice_ldap_certificate_expiration': {
        "title": 'Directory Service LDAP certificate expires in more than 90 days',
        "severity": 'Medium',
        "description": "**AWS Directory Service** Secure LDAP (LDAPS) certificates are assessed for upcoming expiration by comparing each directory's certificate expiration to the current time and identifying those with `<= 90` days remaining.",
        "service": 'directoryservice',
        "recommendation": 'Adopt certificate lifecycle management: inventory LDAPS certificates, alert well before expiry, and automate renewal with staged rollout and overlap. Enforce TLS-only LDAP and disable plaintext fallback. Apply **least privilege** and **separation of duties** to certificate issuance and deployment.'
    },
    'directoryservice_radius_server_security_protocol': {
        "title": 'Directory Service directory RADIUS server uses MS-CHAPv2',
        "severity": 'Medium',
        "description": 'AWS Directory Service RADIUS configuration uses the **authentication protocol** defined for MFA integration. The finding evaluates whether directories with RADIUS enabled are set to `MS-CHAPv2` instead of weaker options like `PAP`, `CHAP`, or `MS-CHAPv1`.',
        "service": 'directoryservice',
        "recommendation": 'Standardize on `MS-CHAPv2` for RADIUS authentication to MFA providers. Disable `PAP`, `CHAP`, and `MS-CHAPv1` to prevent downgrades. Apply least privilege and defense in depth: use strong shared secrets, restrict network access to RADIUS endpoints, and monitor authentication logs for anomalies.'
    },
    'directoryservice_supported_mfa_radius_enabled': {
        "title": 'AWS Directory Service directory has RADIUS-based MFA enabled',
        "severity": 'Medium',
        "description": '**AWS Directory Service directories** are evaluated for **RADIUS-backed multi-factor authentication**, confirming that MFA is configured and the RADIUS integration is active.',
        "service": 'directoryservice',
        "recommendation": 'Enable and enforce **RADIUS-based MFA** for all Directory Service authentications. Apply **least privilege**, harden and monitor the RADIUS infrastructure, rotate shared secrets, and restrict network access (e.g., `UDP/1812`). Use **defense in depth** with segmentation and session controls to limit lateral movement and reduce blast radius.'
    },
    'dlm_ebs_snapshot_lifecycle_policy_exists': {
        "title": 'Region with EBS snapshots has at least one EBS snapshot lifecycle policy defined',
        "severity": 'Medium',
        "description": '**EBS snapshots** are expected to be governed by **Data Lifecycle Manager (DLM) policies** in each Region where snapshots exist.\n\nThe evaluation looks for lifecycle policies that automate snapshot creation, retention, and cleanup for those snapshots.',
        "service": 'dlm',
        "recommendation": 'Implement **DLM lifecycle policies** for all volumes that require backup.\n\n- Schedule creations to meet RPO/RTO\n- Define retention to prevent sprawl and enforce least data exposure\n- Use **least privilege** roles and separation of duties\n- Copy snapshots to another Region/account for **defense in depth**\n- Monitor policy health and coverage with tags'
    },
    'dms_endpoint_mongodb_authentication_enabled': {
        "title": 'DMS MongoDB endpoint has an authentication mechanism enabled',
        "severity": 'Medium',
        "description": '**AWS DMS MongoDB endpoints** use an authentication mechanism. Configuration expects `AuthType` not `no` (e.g., `password`) with an `authMechanism` such as `scram_sha_1` or `mongodb_cr`.',
        "service": 'dms',
        "recommendation": 'Enforce **strong authentication** on MongoDB endpoints: set `AuthType` to `password` and use `authMechanism` like `scram_sha_1`. Apply **least privilege** database accounts, store secrets in **Secrets Manager**, and pair with **TLS** for defense in depth.'
    },
    'dms_endpoint_neptune_iam_authorization_enabled': {
        "title": 'DMS endpoint for Neptune has IAM authorization enabled',
        "severity": 'Medium',
        "description": '**DMS Neptune endpoints** have **IAM authorization** enabled via the endpoint setting `IamAuthEnabled`.',
        "service": 'dms',
        "recommendation": 'Enable **IAM authorization** on Neptune endpoints (`IamAuthEnabled=true`) and use a **least privilege** service role limited to minimal Neptune and S3 permissions.\n\nApply **defense in depth**: restrict network paths, separate duties for migration roles, and monitor access with logs and alerts.'
    },
    'dms_endpoint_redis_in_transit_encryption_enabled': {
        "title": 'DMS endpoint for Redis OSS is encrypted in transit',
        "severity": 'Medium',
        "description": '**DMS Redis OSS endpoints** are assessed for the presence of **TLS** in their endpoint settings, such as `ssl-encryption`, indicating encrypted connections between the DMS replication instance and Redis.',
        "service": 'dms',
        "recommendation": 'Enable **TLS** on Redis OSS endpoints (e.g., `ssl-encryption`) and require server certificate validation. Prohibit plaintext connections, prefer private networking, and enforce **least privilege** for DMS roles to strengthen **defense in depth**.'
    },
    'dms_endpoint_ssl_enabled': {
        "title": 'DMS endpoint has SSL enabled',
        "severity": 'High',
        "description": '**AWS DMS endpoints** have their SSL/TLS mode inspected; any value other than `none` denotes encrypted connections between the replication instance and databases.\n\nSupported modes include `require`, `verify-ca`, and `verify-full`.',
        "service": 'dms',
        "recommendation": 'Configure endpoints to use SSL/TLS at least `require`; prefer `verify-ca` or `verify-full` where supported. Manage trusted CA material and rotate regularly. Apply **defense in depth** with private connectivity and strict IAM, and enforce this posture via policy-as-code and continuous validation.'
    },
    'dms_instance_minor_version_upgrade_enabled': {
        "title": 'DMS replication instance has auto minor version upgrade enabled',
        "severity": 'Medium',
        "description": '**AWS DMS replication instances** are evaluated for the `auto_minor_version_upgrade` setting to confirm **automatic minor engine updates** are enabled during the maintenance window.',
        "service": 'dms',
        "recommendation": 'Enable `auto_minor_version_upgrade` on all replication instances to maintain **continuous patching**.\n- Set a maintenance window and validate in non-prod\n- Monitor release notes and health metrics\n- Enforce **least privilege** for change control\n- Keep **backups** for rollback'
    },
    'dms_instance_multi_az_enabled': {
        "title": 'DMS replication instance has Multi-AZ enabled',
        "severity": 'Medium',
        "description": '**AWS DMS replication instances** are evaluated for **Multi-AZ** configuration. Instances with `multi_az` enabled are treated as having a cross-AZ standby; those without it are identified as single-AZ.',
        "service": 'dms',
        "recommendation": 'Enable **Multi-AZ** (set `multi_az` to `true`) on DMS replication instances that handle production or time-sensitive migrations to ensure redundancy and automatic failover.\n\nApply HA principles: distribute across AZs, test failover, monitor health, and plan maintenance to minimize impact.'
    },
    'dms_instance_no_public_access': {
        "title": 'DMS replication instance is not publicly exposed to the Internet',
        "severity": 'Critical',
        "description": '**AWS DMS replication instances** are evaluated for **public exposure**. Exposure is identified when `PubliclyAccessible` is enabled and an attached security group allows inbound traffic from any address. Private or allowlisted instances are not considered exposed.',
        "service": 'dms',
        "recommendation": 'Adopt a **private-only** design:\n- Disable `PubliclyAccessible`; place instances in private subnets.\n- Enforce **least privilege** security groups (no `0.0.0.0/0`); allow only required sources/ports.\n- Provide access via **VPN**, peering, or Direct Connect.\n- Layer controls (ACLs, monitoring) and restrict IAM to necessary actions.'
    },
    'dms_replication_task_source_logging_enabled': {
        "title": 'DMS replication task has logging enabled and SOURCE_CAPTURE and SOURCE_UNLOAD components set to at least Default severity',
        "severity": 'Medium',
        "description": '**AWS DMS replication tasks** have **logging enabled** and configure `SOURCE_CAPTURE` and `SOURCE_UNLOAD` with severity at least `LOGGER_SEVERITY_DEFAULT` (or higher: `LOGGER_SEVERITY_DEBUG`, `LOGGER_SEVERITY_DETAILED_DEBUG`).',
        "service": 'dms',
        "recommendation": 'Enable and standardize **task logging** for `SOURCE_CAPTURE` and `SOURCE_UNLOAD` at `LOGGER_SEVERITY_DEFAULT` or higher.\n- Centralize logs and alert on anomalies\n- Enforce **least privilege** for log access\n- Set retention to support audits\n- Avoid prolonged `DEBUG` levels, *except during troubleshooting*, to balance visibility and cost'
    },
    'dms_replication_task_target_logging_enabled': {
        "title": 'DMS replication task has TARGET_APPLY and TARGET_LOAD logging enabled with at least default severity',
        "severity": 'Medium',
        "description": '**AWS DMS replication tasks** have target logging enabled, including `TARGET_APPLY` and `TARGET_LOAD`, each set to at least `LOGGER_SEVERITY_DEFAULT`.',
        "service": 'dms',
        "recommendation": 'Enable and maintain **CloudWatch logging** at `LOGGER_SEVERITY_DEFAULT` or higher for target components:\n- Configure `TARGET_APPLY` and `TARGET_LOAD`\n- Enforce least-privilege log access\n- Monitor logs/alerts for anomalies\n- Standardize task settings and validate data for **defense in depth**'
    },
    'documentdb_cluster_backup_enabled': {
        "title": 'DocumentDB cluster has automated backups enabled with retention period of at least 7 days',
        "severity": 'Medium',
        "description": '**Amazon DocumentDB clusters** are evaluated for **automated backups** and an adequate **backup retention period**. Clusters should have `backup_retention_period` set to at least the configured minimum (default `7` days). Values of `0` indicate backups are disabled; values below the threshold are considered insufficient.',
        "service": 'documentdb',
        "recommendation": 'Enable **automated backups** and set retention to meet RPO/RTO (typically `7-35` days).\n- Regularly test point-in-time restores\n- Apply **least privilege** to backup/snapshot management\n- Protect backup artifacts and define stable backup windows\n- Include restores in a tested **disaster recovery** plan'
    },
    'documentdb_cluster_cloudwatch_log_export': {
        "title": 'DocumentDB cluster exports audit and profiler logs to CloudWatch Logs',
        "severity": 'Medium',
        "description": 'Amazon DocumentDB clusters are evaluated for exporting `audit` and `profiler` logs to **CloudWatch Logs**.\nClusters missing one or both log types are identified as lacking complete log export configuration.',
        "service": 'documentdb',
        "recommendation": 'Enable export of both `audit` and `profiler` logs to **CloudWatch Logs** for all clusters and centralize analysis.\nApply **least privilege** to log access, define retention and immutability, integrate with alerting, and use **separation of duties** to protect and regularly review logs for **defense in depth**.'
    },
    'documentdb_cluster_deletion_protection': {
        "title": 'DocumentDB cluster has deletion protection enabled',
        "severity": 'Medium',
        "description": '**Amazon DocumentDB clusters** are evaluated for the `deletion_protection` setting on the cluster configuration.\n\nThe finding highlights clusters where this protection is not enabled.',
        "service": 'documentdb',
        "recommendation": 'Enable **deletion protection** on all non-ephemeral clusters, prioritizing production.\n\nEnforce **least privilege** for delete and modify actions, require change control to toggle protection, and implement **defense in depth** with automation that continuously enforces this setting. *Before decommissioning*, take a final snapshot.'
    },
    'documentdb_cluster_multi_az_enabled': {
        "title": 'DocumentDB cluster has Multi-AZ enabled',
        "severity": 'Medium',
        "description": '**Amazon DocumentDB clusters** with **Multi-AZ** (`multi_az`) indicate deployment of a primary and one or more replicas across Availability Zones.',
        "service": 'documentdb',
        "recommendation": 'Enable **Multi-AZ** for DocumentDB and distribute instances across distinct AZs.\n- Maintain at least one replica\n- Set promotion priorities to guide failover\n- Test failover regularly and use resilient client retries\n\nThis builds **fault tolerance** and preserves service availability.'
    },
    'documentdb_cluster_public_snapshot': {
        "title": 'DocumentDB manual cluster snapshot is not shared publicly',
        "severity": 'Critical',
        "description": '**Amazon DocumentDB** manual cluster snapshot visibility is evaluated to detect snapshots marked as **public** instead of limited to specified AWS accounts.',
        "service": 'documentdb',
        "recommendation": 'Keep snapshot visibility `Private` and share only with trusted accounts under **least privilege**. Prefer **CMEK encryption** to enforce key-based access and prevent public sharing. Periodically review sharing lists, restrict IAM permissions that alter visibility, and monitor for exposure as **defense in depth**.'
    },
    'documentdb_cluster_storage_encrypted': {
        "title": 'DocumentDB cluster storage is encrypted at rest',
        "severity": 'Medium',
        "description": "**Amazon DocumentDB clusters** are assessed for **storage encryption at rest** via the cluster's `encrypted` setting.\n\nIt identifies clusters where data volumes, automated backups, and snapshots aren't protected by AWS KMS-managed encryption.",
        "service": 'documentdb',
        "recommendation": "Enable **storage encryption at rest** for all DocumentDB clusters and prefer **customer-managed KMS keys** for control over access, rotation, and revocation. Apply **least privilege** to key usage, enforce **separation of duties**, and monitor key and snapshot access. *If a cluster isn't encrypted*, migrate to a new encrypted cluster."
    },
    'drs_job_exist': {
        "title": 'Region has AWS Elastic Disaster Recovery (DRS) enabled with at least one recovery job',
        "severity": 'Medium',
        "description": '**AWS Elastic Disaster Recovery** is assessed per Region to verify the service is **initialized** and that at least one **recovery or drill job** exists, demonstrating that failover has been exercised.',
        "service": 'drs',
        "recommendation": 'Enable DRS in required Regions and protect critical workloads. Define RTO/RPO and run **regular recovery drills** to validate launch settings and dependencies. Apply **least privilege**, monitor replication health, and document failover procedures to ensure consistent, repeatable recovery.'
    },
    'dynamodb_accelerator_cluster_encryption_enabled': {
        "title": 'DynamoDB DAX cluster has encryption at rest enabled',
        "severity": 'Medium',
        "description": "**Amazon DynamoDB Accelerator (DAX) clusters** are evaluated for **server-side `encryption at rest`**. The finding indicates whether the cluster's on-disk cache, configuration, and logs are encrypted using service-managed keys.",
        "service": 'dynamodb',
        "recommendation": 'Provision DAX clusters with **`encryption at rest`** enabled. Apply **least privilege** for DAX administration and data access, and monitor with logging.\n\nAdopt **defense in depth**: enable encryption in transit, restrict network exposure, and avoid caching highly sensitive data. Re-create unencrypted clusters to enforce this setting.'
    },
    'dynamodb_accelerator_cluster_in_transit_encryption_enabled': {
        "title": 'DynamoDB Accelerator (DAX) cluster has encryption in transit enabled',
        "severity": 'Medium',
        "description": '**DAX clusters** have endpoint encryption set to `TLS`, enforcing **encryption in transit** for client connections to the cluster',
        "service": 'dynamodb',
        "recommendation": 'Enforce **TLS** for all DAX endpoints and clients (`encryption in transit`). If an existing cluster lacks it, create a new TLS-enabled cluster and migrate.\n\nApply **defense in depth**: restrict network paths, keep access private, and use **least privilege** IAM to reduce blast radius.'
    },
    'dynamodb_accelerator_cluster_multi_az': {
        "title": 'DynamoDB Accelerator (DAX) cluster has nodes in multiple Availability Zones',
        "severity": 'Medium',
        "description": '**Amazon DynamoDB Accelerator (DAX)** cluster node placement across **Availability Zones** is evaluated. Clusters with nodes in more than one AZ within the Region are recognized as multi-AZ; clusters whose nodes reside in a single AZ are recognized as single-AZ.',
        "service": 'dynamodb',
        "recommendation": 'Deploy **DAX clusters** with at least `3` nodes spread across distinct **Availability Zones** to ensure fault tolerance. Use subnet groups spanning multiple AZs, access via the cluster endpoint, and validate **failover** regularly. Monitor capacity to avoid single-AZ or single-node dependencies.'
    },
    'dynamodb_table_autoscaling_enabled': {
        "title": 'DynamoDB table uses on-demand capacity or has auto scaling enabled for read and write capacity units',
        "severity": 'Medium',
        "description": '**DynamoDB tables** use **automatic capacity scaling** via `on-demand` mode or `PROVISIONED` mode with **auto scaling** enabled for both `read` and `write` capacity units.\n\nProvisioned tables are evaluated for scaling on both dimensions.',
        "service": 'dynamodb',
        "recommendation": 'Adopt **elastic capacity**: prefer `on-demand` for unpredictable traffic, or use `PROVISIONED` with **auto scaling** on both reads and writes.\n\nDefine safe utilization targets and bounds, monitor consumption, and plan for bursts to maintain **availability** and **resilience** over manual fixed throughput.'
    },
    'dynamodb_table_cross_account_access': {
        "title": 'DynamoDB table resource-based policy does not allow cross-account access',
        "severity": 'Medium',
        "description": '**DynamoDB tables** are evaluated for **resource-based policies** that permit cross-account or public principals.\n\nTables without a resource policy, or with policies restricted to the same account, are identified as isolated configurations.',
        "service": 'dynamodb',
        "recommendation": 'Apply **least privilege**:\n- Avoid cross-account data access; *if required*, allow only named principals\n- Constrain with `aws:PrincipalOrgID`, `aws:SourceVpc`, `aws:PrincipalArn`; add `Deny` guardrails\n- Enable **Block Public Access** and monitor with **IAM Access Analyzer**'
    },
    'dynamodb_table_deletion_protection_enabled': {
        "title": 'DynamoDB table has deletion protection enabled',
        "severity": 'Medium',
        "description": '**DynamoDB tables** have **deletion protection** enabled via the `deletion protection` setting, meaning delete operations require this setting to be disabled first',
        "service": 'dynamodb',
        "recommendation": 'Enable **deletion protection** on critical tables.\n- Enforce **least privilege** to restrict who can modify this setting\n- Require change control to disable it before planned deletes\n- Combine with **PITR** and backups for defense in depth\n- Use automation to make this the default for new tables'
    },
    'dynamodb_table_protected_by_backup_plan': {
        "title": 'DynamoDB table is protected by a backup plan',
        "severity": 'Medium',
        "description": '**DynamoDB tables** are evaluated for inclusion in an **AWS Backup backup plan** through resource assignments, including explicit tables, resource-type wildcards, or all-resources coverage.\n\nThe result indicates whether a table is governed by scheduled backups and retention defined by the plan.',
        "service": 'dynamodb',
        "recommendation": 'Place all critical tables under an **AWS Backup backup plan** following **defense in depth** and **least privilege**:\n- Use tag-based assignments for coverage at scale\n- Define schedules, retention, and cross-Region/account copies\n- Enable **Vault Lock** for immutability\n- Regularly test restores and restrict backup deletion'
    },
    'dynamodb_tables_kms_cmk_encryption_enabled': {
        "title": 'DynamoDB table is encrypted at rest with AWS KMS',
        "severity": 'Medium',
        "description": '**DynamoDB tables** use **AWS KMS keys** (`KMS`) for encryption at rest instead of the default service-owned key',
        "service": 'dynamodb',
        "recommendation": 'Encrypt tables with **KMS keys** in your account-prefer **customer-managed keys** for sensitive data.\n\n- Enforce least-privilege key policies and scope grants\n- Enable rotation and monitor key usage\n- Separate duties for key admins vs data users\n- Restrict which principals can use the key for DynamoDB'
    },
    'dynamodb_tables_pitr_enabled': {
        "title": 'DynamoDB table has point-in-time recovery (PITR) enabled',
        "severity": 'Medium',
        "description": '**DynamoDB tables** have **Point-in-Time Recovery** (`PITR`) enabled',
        "service": 'dynamodb',
        "recommendation": 'Enable **PITR** on critical tables and set a recovery window aligned to your RPO (1-35 days). Enforce **least privilege** on who can modify backup settings. Regularly test restores and monitor backup status. Embed PITR in IaC and change control for consistency, and apply **defense in depth** with on-demand backups for key milestones.'
    },
    'ec2_ami_public': {
        "title": 'Ensure there are no EC2 AMIs set as Public.',
        "severity": 'Critical',
        "description": 'Ensure there are no EC2 AMIs set as Public.',
        "service": 'ec2',
        "recommendation": 'We recommend your EC2 AMIs are not publicly accessible, or generally available in the Community AMIs.'
    },
    'ec2_client_vpn_endpoint_connection_logging_enabled': {
        "title": 'EC2 Client VPN endpoints should have client connection logging enabled.',
        "severity": 'Low',
        "description": "This control checks whether an AWS Client VPN endpoint has client connection logging enabled. The control fails if the endpoint doesn't have client connection logging enabled.",
        "service": 'ec2',
        "recommendation": 'To enable connection logging, see Enable connection logging for an existing Client VPN endpoint in the AWS Client VPN Administrator Guide.'
    },
    'ec2_ebs_default_encryption': {
        "title": 'Check if EBS Default Encryption is activated.',
        "severity": 'Medium',
        "description": 'Check if EBS Default Encryption is activated.',
        "service": 'ec2',
        "recommendation": 'Enable Encryption. Use a CMK where possible. It will provide additional management and privacy benefits.'
    },
    'ec2_ebs_public_snapshot': {
        "title": 'Ensure there are no EBS Snapshots set as Public.',
        "severity": 'Critical',
        "description": 'Ensure there are no EBS Snapshots set as Public.',
        "service": 'ec2',
        "recommendation": 'Ensure the snapshot should be shared.'
    },
    'ec2_ebs_snapshot_account_block_public_access': {
        "title": 'Ensure that public access to EBS snapshots is disabled',
        "severity": 'High',
        "description": 'EBS snapshots can be shared with other AWS accounts or made public. By default, EBS snapshots are private and only the AWS account that created the snapshot can access it. If an EBS snapshot is shared with another AWS account or made public, the data in the snapshot can be accessed by the other account or by anyone on the internet. Ensure that public access to EBS snapshots is disabled.',
        "service": 'ec2',
        "recommendation": 'Use the following procedures to configure and monitor block public access for snapshots.'
    },
    'ec2_ebs_snapshots_encrypted': {
        "title": 'Check if EBS snapshots are encrypted.',
        "severity": 'Medium',
        "description": 'Check if EBS snapshots are encrypted.',
        "service": 'ec2',
        "recommendation": 'Encrypt all EBS Snapshot and Enable Encryption by default. You can configure your AWS account to enforce the encryption of the new EBS volumes and snapshot copies that you create. For example, Amazon EBS encrypts the EBS volumes created when you launch an instance and the snapshots that you copy from an unencrypted snapshot.'
    },
    'ec2_ebs_volume_encryption': {
        "title": 'Ensure there are no EBS Volumes unencrypted.',
        "severity": 'Medium',
        "description": 'Ensure there are no EBS Volumes unencrypted.',
        "service": 'ec2',
        "recommendation": 'Encrypt all EBS volumes and Enable Encryption by default You can configure your AWS account to enforce the encryption of the new EBS volumes and snapshot copies that you create. For example, Amazon EBS encrypts the EBS volumes created when you launch an instance and the snapshots that you copy from an unencrypted snapshot.'
    },
    'ec2_ebs_volume_protected_by_backup_plan': {
        "title": 'Amazon EBS volumes should be protected by a backup plan.',
        "severity": 'Low',
        "description": "Evaluates if an Amazon EBS volume in in-use state is covered by a backup plan. The check fails if an EBS volume isn't covered by a backup plan. If you set the backupVaultLockCheck parameter equal to true, the control passes only if the EBS volume is backed up in an AWS Backup locked vault.",
        "service": 'ec2',
        "recommendation": 'Ensure that all in-use Amazon EBS volumes are included in a backup plan, and consider using AWS Backup Vault Lock for additional protection.'
    },
    'ec2_ebs_volume_snapshots_exists': {
        "title": 'Check if EBS snapshots exists.',
        "severity": 'Medium',
        "description": 'Check if EBS snapshots exists.',
        "service": 'ec2',
        "recommendation": 'Creating point-in-time EBS snapshots periodically will allow you to handle efficiently your data recovery process in the event of a failure, to save your data before shutting down an EC2 instance, to back up data for geographical expansion and to maintain your disaster recovery stack up to date.'
    },
    'ec2_elastic_ip_shodan': {
        "title": 'Check if any of the Elastic or Public IP are in Shodan (requires Shodan API KEY).',
        "severity": 'High',
        "description": 'Check if any of the Elastic or Public IP are in Shodan (requires Shodan API KEY).',
        "service": 'ec2',
        "recommendation": 'Check Identified IPs, consider changing them to private ones and delete them from Shodan.'
    },
    'ec2_elastic_ip_unassigned': {
        "title": 'Check if there is any unassigned Elastic IP.',
        "severity": 'Low',
        "description": 'Check if there is any unassigned Elastic IP.',
        "service": 'ec2',
        "recommendation": 'Ensure Elastic IPs are not unassigned.'
    },
    'ec2_instance_account_imdsv2_enabled': {
        "title": 'Ensure Instance Metadata Service Version 2 (IMDSv2) is enforced for EC2 instances at the account level to protect against SSRF vulnerabilities.',
        "severity": 'High',
        "description": 'Ensure Instance Metadata Service Version 2 (IMDSv2) is enforced for EC2 instances at the account level to protect against SSRF vulnerabilities.',
        "service": 'ec2',
        "recommendation": 'Enable Instance Metadata Service Version 2 (IMDSv2) on the EC2 instances. Apply this configuration at the account level for each AWS Region to set the default instance metadata version.'
    },
    'ec2_instance_detailed_monitoring_enabled': {
        "title": 'Check if EC2 instances have detailed monitoring enabled.',
        "severity": 'Low',
        "description": 'Check if EC2 instances have detailed monitoring enabled.',
        "service": 'ec2',
        "recommendation": 'Enable detailed monitoring for EC2 instances to gain better insights into performance metrics.'
    },
    'ec2_instance_imdsv2_enabled': {
        "title": 'Check if EC2 Instance Metadata Service Version 2 (IMDSv2) is Enabled and Required.',
        "severity": 'High',
        "description": 'Check if EC2 Instance Metadata Service Version 2 (IMDSv2) is Enabled and Required.',
        "service": 'ec2',
        "recommendation": "If you don't need IMDS you can turn it off. Using aws-cli you can force the instance to use only IMDSv2."
    },
    'ec2_instance_internet_facing_with_instance_profile': {
        "title": 'Check for internet facing EC2 instances with Instance Profiles attached.',
        "severity": 'Medium',
        "description": 'Check for internet facing EC2 instances with Instance Profiles attached.',
        "service": 'ec2',
        "recommendation": 'Use an ALB and apply WAF ACL.'
    },
    'ec2_instance_managed_by_ssm': {
        "title": 'Check if EC2 instances are managed by Systems Manager.',
        "severity": 'Medium',
        "description": 'Check if EC2 instances are managed by Systems Manager.',
        "service": 'ec2',
        "recommendation": 'Verify and apply Systems Manager Prerequisites.'
    },
    'ec2_instance_older_than_specific_days': {
        "title": 'Check EC2 Instances older than specific days.',
        "severity": 'Medium',
        "description": 'Check EC2 Instances older than specific days.',
        "service": 'ec2',
        "recommendation": 'Check if software running in the instance is up to date and patched accordingly. Use AWS Systems Manager to patch instances and view patching compliance information.'
    },
    'ec2_instance_paravirtual_type': {
        "title": 'Amazon EC2 paravirtual virtualization type should not be used.',
        "severity": 'Medium',
        "description": 'Ensure that the virtualization type of an EC2 instance is not paravirtual. The control fails if the virtualizationType of the EC2 instance is set to paravirtual.',
        "service": 'ec2',
        "recommendation": 'To update an EC2 instance to a new instance type, see Change the instance type in the Amazon EC2 User Guide.'
    },
    'ec2_instance_port_cassandra_exposed_to_internet': {
        "title": 'Ensure no EC2 instances allow ingress from the internet to Cassandra ports (TCP 7000, 7001, 7199, 9042, 9160).',
        "severity": 'Critical',
        "description": 'Ensure no EC2 instances allow ingress from the internet to Cassandra ports (TCP 7000, 7001, 7199, 9042, 9160).',
        "service": 'ec2',
        "recommendation": 'Modify the security group to remove the rule that allows ingress from the internet to TCP ports 7000, 7001, 7199, 9042 or 9160.'
    },
    'ec2_instance_port_cifs_exposed_to_internet': {
        "title": 'Ensure no EC2 instances allow ingress from the internet to TCP port 139 or 445 (CIFS).',
        "severity": 'Critical',
        "description": 'Ensure no EC2 instances allow ingress from the internet to TCP port 139 or 445 (CIFS).',
        "service": 'ec2',
        "recommendation": 'Modify the security group to remove the rule that allows ingress from the internet to TCP port 139 or 445 (CIFS).'
    },
    'ec2_instance_port_elasticsearch_kibana_exposed_to_internet': {
        "title": 'Ensure no EC2 instances allow ingress from the internet to Elasticsearch and Kibana ports (TCP 9200, 9300, 5601).',
        "severity": 'Critical',
        "description": 'Ensure no EC2 instances allow ingress from the internet to Elasticsearch and Kibana ports (TCP 9200, 9300, 5601).',
        "service": 'ec2',
        "recommendation": 'Modify the security group to remove the rule that allows ingress from the internet to TCP ports 9200, 9300, 5601.'
    },
    'ec2_instance_port_ftp_exposed_to_internet': {
        "title": 'Ensure no EC2 instances allow ingress from the internet to TCP port 20 or 21 (FTP)',
        "severity": 'Critical',
        "description": 'Ensure no EC2 instances allow ingress from the internet to TCP port 20 or 21 (FTP).',
        "service": 'ec2',
        "recommendation": 'Modify the security group to remove the rule that allows ingress from the internet to TCP port 20 or 21 (FTP).'
    },
    'ec2_instance_port_kafka_exposed_to_internet': {
        "title": 'Ensure no EC2 instances allow ingress from the internet to TCP port 9092 (Kafka).',
        "severity": 'Critical',
        "description": 'Ensure no EC2 instances allow ingress from the internet to TCP port 9092 (Kafka).',
        "service": 'ec2',
        "recommendation": 'Modify the security group associated with the EC2 instance to remove the rule that allows ingress from the internet to TCP port 9092 (Kafka).'
    },
    'ec2_instance_port_kerberos_exposed_to_internet': {
        "title": 'Ensure no EC2 instances allow ingress from the internet to TCP port 88, 464, 749 or 750 (Kerberos).',
        "severity": 'Critical',
        "description": 'Ensure no EC2 instances allow ingress from the internet to TCP port 88, 464, 749 or 750 (Kerberos).',
        "service": 'ec2',
        "recommendation": 'Modify the security group to remove the rule that allows ingress from the internet to TCP port 88, 464, 749 or 750 (Kerberos).'
    },
    'ec2_instance_port_ldap_exposed_to_internet': {
        "title": 'Ensure no EC2 instances allow ingress from the internet to TCP port 389 or 636 (LDAP).',
        "severity": 'Critical',
        "description": 'Ensure no EC2 instances allow ingress from the internet to TCP port 389 or 636 (LDAP).',
        "service": 'ec2',
        "recommendation": 'Modify the security group to remove the rule that allows ingress from the internet to TCP port 389 or 636 (LDAP).'
    },
    'ec2_instance_port_memcached_exposed_to_internet': {
        "title": 'Ensure no EC2 instances allow ingress from the internet to TCP port 11211 (Memcached).',
        "severity": 'Critical',
        "description": 'Ensure no EC2 instances allow ingress from the internet to TCP port 11211 (Memcached).',
        "service": 'ec2',
        "recommendation": 'Modify the security group associated with the EC2 instance to remove the rule that allows ingress from the internet to TCP port 11211 (Memcached).'
    },
    'ec2_instance_port_mongodb_exposed_to_internet': {
        "title": 'Ensure no EC2 instances allow ingress from the internet to TCP port 27017 or 27018 (MongoDB)',
        "severity": 'Critical',
        "description": 'Ensure no EC2 instances allow ingress from the internet to TCP port 27017 or 27018 (MongoDB).',
        "service": 'ec2',
        "recommendation": 'Modify the security group to remove the rule that allows ingress from the internet to TCP port 27017 or 27018 (MongoDB).'
    },
    'ec2_instance_port_mysql_exposed_to_internet': {
        "title": 'Ensure no EC2 instances allow ingress from the internet to TCP port 3306 (MySQL).',
        "severity": 'Critical',
        "description": 'Ensure no EC2 instances allow ingress from the internet to TCP port 3306 (MySQL).',
        "service": 'ec2',
        "recommendation": 'Modify the security group associated with the EC2 instance to remove the rule that allows ingress from the internet to TCP port 3306 (MySQL).'
    },
    'ec2_instance_port_oracle_exposed_to_internet': {
        "title": 'Ensure no EC2 instances allow ingress from the internet to TCP port 1521, 2483 or 2484 (Oracle).',
        "severity": 'Critical',
        "description": 'Ensure no EC2 instances allow ingress from the internet to TCP port 1521, 2483 or 2484 (Oracle).',
        "service": 'ec2',
        "recommendation": 'Modify the security group to remove the rule that allows ingress from the internet to TCP port 1521, 2483 or 2484.'
    },
    'ec2_instance_port_postgresql_exposed_to_internet': {
        "title": 'Ensure no EC2 instances allow ingress from the internet to TCP port 5432 (PostgreSQL)',
        "severity": 'Critical',
        "description": 'Ensure no EC2 instances allow ingress from the internet to TCP port 5432 (PostgreSQL).',
        "service": 'ec2',
        "recommendation": 'Modify the security group associated with the EC2 instance to remove the rule that allows ingress from the internet to TCP port 5432 (PostgreSQL).'
    },
    'ec2_instance_port_rdp_exposed_to_internet': {
        "title": 'Ensure no EC2 instances allow ingress from the internet to TCP port 3389 (RDP)',
        "severity": 'Critical',
        "description": 'Ensure no EC2 instances allow ingress from the internet to TCP port 3389 (RDP).',
        "service": 'ec2',
        "recommendation": 'Modify the security group associated with the EC2 instance to remove the rule that allows ingress from the internet to TCP port 3389 (RDP).'
    },
    'ec2_instance_port_redis_exposed_to_internet': {
        "title": 'Ensure no EC2 instances allow ingress from the internet to TCP port 6379 (Redis).',
        "severity": 'Critical',
        "description": 'Ensure no EC2 instances allow ingress from the internet to TCP port 6379 (Redis).',
        "service": 'ec2',
        "recommendation": 'Modify the security group associated with the EC2 instance to remove the rule that allows ingress from the internet to TCP port 6379 (Redis).'
    },
    'ec2_instance_port_sqlserver_exposed_to_internet': {
        "title": 'Ensure no EC2 instances allow ingress from the internet to TCP port 1433 or 1434 (SQL Server).',
        "severity": 'Critical',
        "description": 'Ensure no EC2 instances allow ingress from the internet to TCP port 1433 or 1434 (SQL Server).',
        "service": 'ec2',
        "recommendation": 'Modify the security group to remove the rule that allows ingress from the internet to TCP port 1433 or 1434 (SQL Server).'
    },
    'ec2_instance_port_ssh_exposed_to_internet': {
        "title": 'Ensure no EC2 instances allow ingress from the internet to TCP port 22 (SSH)',
        "severity": 'Critical',
        "description": 'Ensure no EC2 instances allow ingress from the internet to TCP port 22 (SSH).',
        "service": 'ec2',
        "recommendation": 'Modify the security group associated with the EC2 instance to remove the rule that allows ingress from the internet to TCP port 22.'
    },
    'ec2_instance_port_telnet_exposed_to_internet': {
        "title": 'Ensure no EC2 instances allow ingress from the internet to TCP port 23 (Telnet).',
        "severity": 'Critical',
        "description": 'Ensure no EC2 instances allow ingress from the internet to TCP port 23 (Telnet).',
        "service": 'ec2',
        "recommendation": 'Modify the security group associated with the EC2 instance to remove the rule that allows ingress from the internet to TCP port 23.'
    },
    'ec2_instance_profile_attached': {
        "title": 'Ensure IAM instance roles are used for AWS resource access from instances',
        "severity": 'Medium',
        "description": 'Ensure IAM instance roles are used for AWS resource access from instances.',
        "service": 'ec2',
        "recommendation": 'Create an IAM instance role if necessary and attach it to the corresponding EC2 instance..'
    },
    'ec2_instance_public_ip': {
        "title": 'Check for EC2 Instances with Public IP.',
        "severity": 'Medium',
        "description": 'Check for EC2 Instances with Public IP.',
        "service": 'ec2',
        "recommendation": 'Use an ALB and apply WAF ACL.'
    },
    'ec2_instance_secrets_user_data': {
        "title": 'Find secrets in EC2 User Data.',
        "severity": 'Critical',
        "description": 'Find secrets in EC2 User Data.',
        "service": 'ec2',
        "recommendation": 'Implement automated detective control (e.g. using tools like Prowler) to scan accounts for passwords and secrets. Use secrets manager service to store and retrieve passwords and secrets.'
    },
    'ec2_instance_uses_single_eni': {
        "title": 'Amazon EC2 instances should not use multiple ENIs',
        "severity": 'Low',
        "description": 'This control checks whether an EC2 instance uses multiple Elastic Network Interfaces (ENIs) or Elastic Fabric Adapters (EFAs). This control passes if a single network adapter is used. The control includes an optional parameter list to identify the allowed ENIs. This control also fails if an EC2 instance that belongs to an Amazon EKS cluster uses more than one ENI. If your EC2 instances need to have multiple ENIs as part of an Amazon EKS cluster, you can suppress those control findings.',
        "service": 'ec2',
        "recommendation": 'To detach a network interface from an EC2 instance, follow the instructions in the Amazon EC2 User Guide.'
    },
    'ec2_instance_with_outdated_ami': {
        "title": 'Check for EC2 Instances Using Outdated AMIs',
        "severity": 'High',
        "description": 'This check identifies EC2 instances using outdated Amazon Machine Images (AMIs) by auditing instances to gather AMI IDs, comparing them against the latest available versions, verifying suppo and security update status, and checking for deprecation.',
        "service": 'ec2',
        "recommendation": 'Regularly update your EC2 instances to use the latest AMIs to ensure they receive the latest security patches and updates.'
    },
    'ec2_launch_template_imdsv2_required': {
        "title": 'Amazon EC2 launch templates should have IMDSv2 enabled and required.',
        "severity": 'High',
        "description": 'This control checks if Amazon EC2 launch templates are configured with IMDSv2 enabled and required. The control fails if IMDSv2 is not enabled or required in the launch template versions.',
        "service": 'ec2',
        "recommendation": 'To ensure EC2 launch templates have IMDSv2 enabled and required, update the template to configure the Instance Metadata Service Version 2 as required.'
    },
    'ec2_launch_template_no_public_ip': {
        "title": 'Amazon EC2 launch templates should not assign public IPs to network interfaces.',
        "severity": 'High',
        "description": 'This control checks if Amazon EC2 launch templates are configured to assign public IP addresses to network interfaces upon launch. The control fails if an EC2 launch template is configured to assign a public IP address to network interfaces or if there is at least one network interface that has a public IP address.',
        "service": 'ec2',
        "recommendation": 'To update an EC2 launch template, see Change the default network interface settings in the Amazon EC2 Auto Scaling User Guide.'
    },
    'ec2_launch_template_no_secrets': {
        "title": 'Find secrets in EC2 Launch Template',
        "severity": 'Critical',
        "description": 'Find secrets in EC2 Launch Template',
        "service": 'ec2',
        "recommendation": 'Do not include sensitive information in user data within the launch templates, try to use Secrets Manager instead.'
    },
    'ec2_networkacl_allow_ingress_any_port': {
        "title": 'Ensure no Network ACLs allow ingress from 0.0.0.0/0 to any port.',
        "severity": 'Medium',
        "description": 'Ensure no Network ACLs allow ingress from 0.0.0.0/0 to any port.',
        "service": 'ec2',
        "recommendation": 'Apply Zero Trust approach. Implement a process to scan and remediate unrestricted or overly permissive network acls. Recommended best practices is to narrow the definition for the minimum ports required.'
    },
    'ec2_networkacl_allow_ingress_tcp_port_22': {
        "title": 'Ensure no Network ACLs allow ingress from 0.0.0.0/0 to SSH port 22',
        "severity": 'Medium',
        "description": 'Ensure no Network ACLs allow ingress from 0.0.0.0/0 to SSH port 22',
        "service": 'ec2',
        "recommendation": 'Apply Zero Trust approach. Implement a process to scan and remediate unrestricted or overly permissive network acls. Recommended best practices is to narrow the definition for the minimum ports required.'
    },
    'ec2_networkacl_allow_ingress_tcp_port_3389': {
        "title": 'Ensure no Network ACLs allow ingress from 0.0.0.0/0 to Microsoft RDP port 3389',
        "severity": 'Medium',
        "description": 'Ensure no Network ACLs allow ingress from 0.0.0.0/0 to Microsoft RDP port 3389',
        "service": 'ec2',
        "recommendation": 'Apply Zero Trust approach. Implement a process to scan and remediate unrestricted or overly permissive network acls. Recommended best practices is to narrow the definition for the minimum ports required.'
    },
    'ec2_networkacl_unused': {
        "title": 'Unused Network Access Control Lists should be removed.',
        "severity": 'Low',
        "description": "Ensure that there are no unused network access control lists (network ACLs) in your virtual private cloud (VPC). The control fails if the network ACL isn't associated with a subnet. The control doesn't generate findings for an unused default network ACL.",
        "service": 'ec2',
        "recommendation": 'For instructions on deleting an unused network ACL, see Deleting a network ACL in the Amazon VPC User Guide.'
    },
    'ec2_securitygroup_allow_ingress_from_internet_to_all_ports': {
        "title": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to all ports.',
        "severity": 'Critical',
        "description": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to all ports.',
        "service": 'ec2',
        "recommendation": 'Use a Zero Trust approach. Narrow ingress traffic as much as possible. Consider north-south as well as east-west traffic.'
    },
    'ec2_securitygroup_allow_ingress_from_internet_to_any_port': {
        "title": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to any port.',
        "severity": 'High',
        "description": "Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to any port and not attached to a network interface with not allowed network interface types or instance owners. By default, the allowed network interface types are 'api_gateway_managed' and 'vpc_endpoint', and the allowed instance owners are 'amazon-elb', you can customize these values by setting the 'ec2_allowed_interface_types' and 'ec2_allowed_instance_owners' variables.",
        "service": 'ec2',
        "recommendation": 'Use a Zero Trust approach. Narrow ingress traffic as much as possible. Consider north-south as well as east-west traffic.'
    },
    'ec2_securitygroup_allow_ingress_from_internet_to_high_risk_tcp_ports': {
        "title": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to high risk ports.',
        "severity": 'Critical',
        "description": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to ports 25(SMTP), 110(POP3), 135(RCP), 143(IMAP), 445(CIFS), 3000(Go, Node.js, and Ruby web developemnt frameworks), 4333(ahsp), 5000(Python web development frameworks), 5500(fcp-addr-srvr1), 8080(proxy), 8088(legacy HTTP port).',
        "service": 'ec2',
        "recommendation": 'Use a Zero Trust approach. Narrow ingress traffic as much as possible. Consider north-south as well as east-west traffic.'
    },
    'ec2_securitygroup_allow_ingress_from_internet_to_tcp_port_22': {
        "title": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to SSH port 22.',
        "severity": 'High',
        "description": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to SSH port 22.',
        "service": 'ec2',
        "recommendation": 'Use a Zero Trust approach. Narrow ingress traffic as much as possible. Consider north-south as well as east-west traffic.'
    },
    'ec2_securitygroup_allow_ingress_from_internet_to_tcp_port_3389': {
        "title": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to port 3389.',
        "severity": 'High',
        "description": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to port 3389.',
        "service": 'ec2',
        "recommendation": 'Use a Zero Trust approach. Narrow ingress traffic as much as possible. Consider north-south as well as east-west traffic.'
    },
    'ec2_securitygroup_allow_ingress_from_internet_to_tcp_port_cassandra_7199_9160_8888': {
        "title": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to Cassandra ports 7199 or 9160 or 8888.',
        "severity": 'High',
        "description": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to Cassandra ports 7199 or 9160 or 8888.',
        "service": 'ec2',
        "recommendation": 'Use a Zero Trust approach. Narrow ingress traffic as much as possible. Consider north-south as well as east-west traffic.'
    },
    'ec2_securitygroup_allow_ingress_from_internet_to_tcp_port_elasticsearch_kibana_9200_9300_5601': {
        "title": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to Elasticsearch/Kibana ports.',
        "severity": 'High',
        "description": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to Elasticsearch/Kibana ports.',
        "service": 'ec2',
        "recommendation": 'Use a Zero Trust approach. Narrow ingress traffic as much as possible. Consider north-south as well as east-west traffic.'
    },
    'ec2_securitygroup_allow_ingress_from_internet_to_tcp_port_ftp_20_21': {
        "title": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to FTP ports 20 or 21.',
        "severity": 'High',
        "description": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to FTP ports 20 or 21.',
        "service": 'ec2',
        "recommendation": 'Use a Zero Trust approach. Narrow ingress traffic as much as possible. Consider north-south as well as east-west traffic.'
    },
    'ec2_securitygroup_allow_ingress_from_internet_to_tcp_port_kafka_9092': {
        "title": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to Kafka port 9092.',
        "severity": 'High',
        "description": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to Kafka port 9092.',
        "service": 'ec2',
        "recommendation": 'Use a Zero Trust approach. Narrow ingress traffic as much as possible. Consider north-south as well as east-west traffic.'
    },
    'ec2_securitygroup_allow_ingress_from_internet_to_tcp_port_memcached_11211': {
        "title": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to Memcached port 11211.',
        "severity": 'High',
        "description": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to Memcached port 11211.',
        "service": 'ec2',
        "recommendation": 'Use a Zero Trust approach. Narrow ingress traffic as much as possible. Consider north-south as well as east-west traffic.'
    },
    'ec2_securitygroup_allow_ingress_from_internet_to_tcp_port_mongodb_27017_27018': {
        "title": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to MongoDB ports 27017 and 27018.',
        "severity": 'High',
        "description": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to MongoDB ports 27017 and 27018.',
        "service": 'ec2',
        "recommendation": 'Use a Zero Trust approach. Narrow ingress traffic as much as possible. Consider north-south as well as east-west traffic.'
    },
    'ec2_securitygroup_allow_ingress_from_internet_to_tcp_port_mysql_3306': {
        "title": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to MySQL port 3306.',
        "severity": 'High',
        "description": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to MySQL port 3306.',
        "service": 'ec2',
        "recommendation": 'Use a Zero Trust approach. Narrow ingress traffic as much as possible. Consider north-south as well as east-west traffic.'
    },
    'ec2_securitygroup_allow_ingress_from_internet_to_tcp_port_oracle_1521_2483': {
        "title": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to Oracle ports 1521 or 2483.',
        "severity": 'High',
        "description": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to Oracle ports 1521 or 2483.',
        "service": 'ec2',
        "recommendation": 'Use a Zero Trust approach. Narrow ingress traffic as much as possible. Consider north-south as well as east-west traffic.'
    },
    'ec2_securitygroup_allow_ingress_from_internet_to_tcp_port_postgres_5432': {
        "title": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to Postgres port 5432.',
        "severity": 'High',
        "description": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to Postgres port 5432.',
        "service": 'ec2',
        "recommendation": 'Use a Zero Trust approach. Narrow ingress traffic as much as possible. Consider north-south as well as east-west traffic.'
    },
    'ec2_securitygroup_allow_ingress_from_internet_to_tcp_port_redis_6379': {
        "title": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to Redis port 6379.',
        "severity": 'High',
        "description": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to Redis port 6379.',
        "service": 'ec2',
        "recommendation": 'Use a Zero Trust approach. Narrow ingress traffic as much as possible. Consider north-south as well as east-west traffic.'
    },
    'ec2_securitygroup_allow_ingress_from_internet_to_tcp_port_sql_server_1433_1434': {
        "title": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to Windows SQL Server ports 1433 or 1434.',
        "severity": 'High',
        "description": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to Windows SQL Server ports 1433 or 1434.',
        "service": 'ec2',
        "recommendation": 'Use a Zero Trust approach. Narrow ingress traffic as much as possible. Consider north-south as well as east-west traffic.'
    },
    'ec2_securitygroup_allow_ingress_from_internet_to_tcp_port_telnet_23': {
        "title": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to Telnet port 23.',
        "severity": 'High',
        "description": 'Ensure no security groups allow ingress from 0.0.0.0/0 or ::/0 to Telnet port 23.',
        "service": 'ec2',
        "recommendation": 'Use a Zero Trust approach. Narrow ingress traffic as much as possible. Consider north-south as well as east-west traffic.'
    },
    'ec2_securitygroup_allow_wide_open_public_ipv4': {
        "title": 'Ensure no security groups allow ingress and egress from wide-open IP address with a mask between 0 and 24.',
        "severity": 'High',
        "description": 'Ensure no security groups allow ingress and egress from wide-open IP address with a mask between 0 and 24.',
        "service": 'ec2',
        "recommendation": 'Use a Zero Trust approach. Narrow ingress traffic as much as possible. Consider north-south as well as east-west traffic.'
    },
    'ec2_securitygroup_default_restrict_traffic': {
        "title": 'Ensure the default security group of every VPC restricts all traffic.',
        "severity": 'High',
        "description": 'Ensure the default security group of every VPC restricts all traffic.',
        "service": 'ec2',
        "recommendation": 'Apply Zero Trust approach. Implement a process to scan and remediate unrestricted or overly permissive security groups. Recommended best practices is to narrow the definition for the minimum ports required.'
    },
    'ec2_securitygroup_from_launch_wizard': {
        "title": 'Security Groups created by EC2 Launch Wizard.',
        "severity": 'Medium',
        "description": 'Security Groups created by EC2 Launch Wizard.',
        "service": 'ec2',
        "recommendation": 'Apply Zero Trust approach. Implement a process to scan and remediate security groups created by the EC2 Wizard. Recommended best practices is to use an authorized security group.'
    },
    'ec2_securitygroup_not_used': {
        "title": 'Ensure there are no Security Groups not being used.',
        "severity": 'Low',
        "description": 'Ensure there are no Security Groups not being used.',
        "service": 'ec2',
        "recommendation": 'List all the security groups and then use the cli to check if they are attached to an instance.'
    },
    'ec2_securitygroup_with_many_ingress_egress_rules': {
        "title": 'Find security groups with more than 50 ingress or egress rules.',
        "severity": 'High',
        "description": 'Find security groups with more than 50 ingress or egress rules.',
        "service": 'ec2',
        "recommendation": 'Use a Zero Trust approach. Narrow ingress traffic as much as possible. Consider north-south as well as east-west traffic.'
    },
    'ec2_transitgateway_auto_accept_vpc_attachments': {
        "title": 'Amazon EC2 Transit Gateways should not automatically accept VPC attachment requests',
        "severity": 'High',
        "description": 'Ensure EC2 transit gateways are not automatically accepting shared VPC attachments. We get a fail if a transit gateway is configured to automatically accept shared VPC attachment requests.',
        "service": 'ec2',
        "recommendation": 'Turn off AutoAcceptSharedAttachments to ensure that only authorized VPC attachment requests are accepted'
    },
    'ecr_registry_scan_images_on_push_enabled': {
        "title": 'ECR registry has image scanning on push enabled for all repositories',
        "severity": 'Medium',
        "description": 'Amazon ECR registries with repositories are evaluated for image scanning configured as `scan on push` at the registry level, with scan rules that cover all repositories (no restrictive filters), for either **basic** or **enhanced** scanning.',
        "service": 'ecr',
        "recommendation": 'Enable registry-wide `scan on push` and ensure rules apply to all repositories (no filters). Prefer **enhanced scanning** for broader coverage, and pair with continuous scans when available. Integrate findings into CI/CD gates and alerts to enforce **defense in depth** and block promotion of risky images.'
    },
    'ecr_repositories_lifecycle_policy_enabled': {
        "title": 'ECR repository has a lifecycle policy configured',
        "severity": 'Low',
        "description": 'Amazon ECR repositories have a **lifecycle policy** configured to automatically expire container images based on age, count, or tags.',
        "service": 'ecr',
        "recommendation": 'Implement **lifecycle policies** per repository to expire untagged, old, or excess images and retain a small set of trusted releases. Validate outcomes before applying, review rules regularly, and apply consistently across Regions when replicating. This supports **defense in depth** by reducing image attack surface and operational risk.'
    },
    'ecr_repositories_not_publicly_accessible': {
        "title": 'ECR repository is not publicly accessible',
        "severity": 'Critical',
        "description": '**Amazon ECR repositories** are evaluated for **public exposure** via repository policies that allow anonymous principals (e.g., `Principal: "*"`) to access the repo, including image listing, pulling, or modification.',
        "service": 'ecr',
        "recommendation": 'Apply **least privilege** to repository policies:\n- Avoid `Principal:"*"` and block anonymous access\n- Grant minimal actions to specific accounts/roles\n- Require authenticated pulls/pushes via IAM\n- Use **private connectivity** (e.g., VPC endpoints)\n- Add **defense in depth** with image scanning and signing'
    },
    'ecr_repositories_scan_images_on_push_enabled': {
        "title": '[DEPRECATED] ECR repository has image scanning on push enabled',
        "severity": 'Medium',
        "description": '[DEPRECATED]\n**Amazon ECR repositories** are evaluated for **image scanning on push**; when configured, new image uploads automatically trigger a vulnerability scan (`scan_on_push`).',
        "service": 'ecr',
        "recommendation": 'Enable **image scanning on push** (`scan_on_push`) for all repositories and use findings as promotion gates. Prefer **continuous/enhanced scanning** for defense in depth, set severity thresholds, and block or quarantine noncompliant images. Integrate results with CI/CD and adopt **shift-left** vulnerability management.'
    },
    'ecr_repositories_scan_vulnerabilities_in_latest_image': {
        "title": 'ECR repository latest image is scanned with no vulnerabilities at or above the configured minimum severity',
        "severity": 'Medium',
        "description": '**Amazon ECR repositories** are assessed on the most recent pushed image to confirm a vulnerability scan exists, completed successfully, and that no results meet or exceed the configured minimum severity (e.g., `CRITICAL`, `HIGH`, `MEDIUM`).',
        "service": 'ecr',
        "recommendation": 'Enable **continuous scanning** for repositories and enforce deployment gates at your policy threshold (e.g., `MEDIUM`+).\n\nRebuild images with patched components and updated bases, keep images minimal, and apply **least privilege**. Use **image signing** and CI/CD checks so only scanned, compliant images can run.'
    },
    'ecr_repositories_tag_immutability': {
        "title": 'ECR repository has image tag immutability enabled',
        "severity": 'Medium',
        "description": 'Amazon ECR repositories are assessed for **image tag immutability**. Repositories permitting tag updates (`MUTABLE`) are identified; those enforcing immutable tags (such as `IMMUTABLE`) are recognized.',
        "service": 'ecr',
        "recommendation": 'Enable **tag immutability** so tags map to a single artifact. Use **versioned tags** per build, block retagging in CI/CD, and apply **least privilege** for push actions. Layer **image signing** and admission controls to run only trusted images. *If exceptions are needed, keep them narrow and monitored.*'
    },
    'ecs_cluster_container_insights_enabled': {
        "title": 'ECS cluster has Container Insights enabled or enhanced',
        "severity": 'Medium',
        "description": '**ECS clusters** have CloudWatch **Container Insights** configured via the `containerInsights` setting, accepting `enabled` or `enhanced` values to emit cluster, service, task, and container telemetry.',
        "service": 'ecs',
        "recommendation": 'Enable **Container Insights** on all clusters-prefer `enhanced` for deeper visibility. Apply at account level for new clusters and enforce via automation.\n\nUse **least privilege** for access to metrics/logs, encrypt logs, and set **alarms** on critical metrics. Correlate with app logs and tracing for **defense in depth** and faster incident detection.'
    },
    'ecs_service_fargate_latest_platform_version': {
        "title": 'ECS Fargate service uses the latest Fargate platform version',
        "severity": 'Medium',
        "description": '**ECS Fargate services** use the **latest Fargate platform version** via `platformVersion`=`LATEST` or an explicit value matching the current release for their `platformFamily` (Linux/Windows).',
        "service": 'ecs',
        "recommendation": '- Prefer `platformVersion` `LATEST` to receive patches.\n- If pinning, monitor releases and redeploy quickly to the current version.\n- Automate updates with staged rollouts in CI/CD.\n- Apply **defense in depth** and **least privilege** to limit runtime exploit impact.'
    },
    'ecs_service_no_assign_public_ip': {
        "title": 'ECS service does not have automatic public IP assignment',
        "severity": 'High',
        "description": '**ECS services** are assessed for automatic public IP assignment via the `assignPublicIp` setting in their network configuration.\n\nThe finding indicates whether tasks launched by the service receive a public IP or are limited to private addressing.',
        "service": 'ecs',
        "recommendation": 'Disable `assignPublicIp` to keep tasks private. Expose services through **load balancers** or **private endpoints**, restrict ingress with **least-privilege** security groups, and route egress via **NAT**. Apply **defense in depth** (WAF, TLS, monitoring) and segment networks to minimize blast radius.'
    },
    'ecs_task_definitions_containers_readonly_access': {
        "title": 'ECS task definition has all containers with read-only root filesystems',
        "severity": 'High',
        "description": 'Amazon ECS task definitions specify whether container root filesystems are **read-only** via `readonlyRootFilesystem`. Containers where this setting is absent or set to `false` effectively have write access to the root filesystem.',
        "service": 'ecs',
        "recommendation": "Enforce `readonlyRootFilesystem: true` for containers.\n- Grant write access only via specific volumes required by the app\n- Apply **least privilege** and **defense in depth**: run as non-root, drop unnecessary capabilities, and keep images immutable so runtime writes aren't needed"
    },
    'ecs_task_definitions_host_namespace_not_shared': {
        "title": "ECS task definition does not share the host's process namespace with its containers",
        "severity": 'High',
        "description": "**ECS task definitions** where `pidMode` is `host` are configured to share the host's **process namespace** with containers, rather than using isolated task or private namespaces.",
        "service": 'ecs',
        "recommendation": 'Prefer **isolated PID namespaces**: set `pidMode=task` or use the default per-container namespace. Avoid `host` PID sharing except for tightly controlled diagnostics.\n\nApply **least privilege**: non-root users, minimal capabilities, read-only filesystems; and **defense in depth** with network and runtime controls.'
    },
    'ecs_task_definitions_host_networking_mode_users': {
        "title": 'Amazon ECS task definition does not use host network mode, or non-privileged containers specify a non-root user',
        "severity": 'High',
        "description": '**Amazon ECS task definitions** in `host` network mode are assessed for containers where `privileged=false` and the container `user` is `root` or unset.',
        "service": 'ecs',
        "recommendation": 'Prefer **`awsvpc`** for isolation. If `host` is required, enforce **least privilege**:\n- Run as a non-root `user`\n- Avoid `privileged` unless strictly justified\n- Limit capabilities and exposed ports\n\nApply **defense in depth** with network segmentation and minimal IAM permissions.'
    },
    'ecs_task_definitions_logging_block_mode': {
        "title": 'ECS task definition has container logging in non-blocking mode',
        "severity": 'Low',
        "description": '**ECS task definition containers** use **non-blocking logging mode** via the `logConfiguration.mode` option on the latest active revision',
        "service": 'ecs',
        "recommendation": 'Set `logConfiguration.mode` to `non-blocking` for all containers and size `max-buffer-size` to handle bursts. Keep log destinations in-Region to lower latency. Apply **defense in depth**: decouple application execution from logging, monitor log throughput, and design for backpressure so logging never blocks runtime.'
    },
    'ecs_task_definitions_logging_enabled': {
        "title": 'ECS task definition has logging configured for all containers',
        "severity": 'High',
        "description": '**Amazon ECS task definition** containers specify a **logging configuration** with a non-null `logDriver` for every container in the latest active revision.',
        "service": 'ecs',
        "recommendation": 'Implement centralized, tamper-resistant **container logging** for all tasks. Define a `logDriver` per container and ship logs to a managed destination with restricted access. Apply **least privilege**, encryption, and retention. Monitor and alert on anomalies. *If using external collectors, ensure equivalent coverage and durability.*'
    },
    'ecs_task_definitions_no_environment_secrets': {
        "title": 'ECS task definition has no secrets in environment variables',
        "severity": 'Critical',
        "description": '**ECS task definitions** are analyzed for **plaintext secrets** placed in container `environment` variables. It identifies values that resemble credentials (keys, tokens, passwords) within container definitions.',
        "service": 'ecs',
        "recommendation": 'Store secrets in **AWS Secrets Manager** or **SSM Parameter Store** and inject them at runtime instead of plaintext env vars.\n\nApply **least privilege** via task roles, enable regular **rotation**, avoid logging secret values, and prefer **ephemeral credentials** for downstream services.'
    },
    'ecs_task_definitions_no_privileged_containers': {
        "title": 'ECS task definition has no privileged containers',
        "severity": 'High',
        "description": '**Amazon ECS task definitions** are evaluated for containers configured with **privileged mode** (`privileged: true`).\n\nThe outcome indicates whether any container definition enables this setting.',
        "service": 'ecs',
        "recommendation": 'Run containers without elevated rights (`privileged: false`) and as non-root (`user`). Apply **least privilege**:\n- Grant only required Linux capabilities via `capDrop`/`capAdd`\n- Prefer `readonlyRootFilesystem: true`\n- Isolate networks and separate duties\n- Monitor with logging to support defense in depth'
    },
    'ecs_task_set_no_assign_public_ip': {
        "title": 'ECS task set does not automatically assign a public IP address',
        "severity": 'High',
        "description": '**ECS task sets** are assessed for **automatic public IP assignment** via `AssignPublicIP`. When set to `ENABLED`, tasks are given public addresses in their network configuration.',
        "service": 'ecs',
        "recommendation": 'Disable **automatic public IPs** on task sets.\n\nUse private subnets behind controlled entry points (load balancers, API gateways, or service discovery). Enforce **least privilege** security groups and **defense in depth**. Prefer private connectivity (VPC endpoints/VPN). *Expose only frontends, not tasks.*'
    },
    'efs_access_point_enforce_root_directory': {
        "title": 'EFS file system has no access points allowing access to the root directory',
        "severity": 'Medium',
        "description": "**Amazon EFS access points** are evaluated to ensure they enforce a non-root directory. The check identifies access points whose configured root directory `Path` is `/`, meaning clients would mount the file system's root instead of a scoped subdirectory.",
        "service": 'efs',
        "recommendation": 'Apply **least privilege**: set each access point `Path` to a dedicated subdirectory and avoid `/`.\n- Use per-application access points\n- Enforce POSIX identity and directory permissions\n- Layer controls (network segmentation, monitoring) for **defense in depth**'
    },
    'efs_access_point_enforce_user_identity': {
        "title": 'EFS file system has all access points with a defined POSIX user',
        "severity": 'Medium',
        "description": '**Amazon EFS access points** are evaluated for a defined **POSIX user** (`uid`, `gid`, optional secondary groups). The check inspects each access point on a file system and flags those without a configured POSIX user identity.',
        "service": 'efs',
        "recommendation": 'Enforce a **POSIX user identity** on every access point using least-privilege `uid`/`gid` (avoid `0`). Apply **separation of duties** with dedicated access points per application and minimal groups. Use **IAM** to require access point usage and add **defense in depth** by enforcing a restricted root directory.'
    },
    'efs_encryption_at_rest_enabled': {
        "title": 'EFS file system has encryption at rest enabled',
        "severity": 'Medium',
        "description": '**Amazon EFS file system** has **encryption at rest** enabled using AWS KMS to protect file data and metadata stored on the service',
        "service": 'efs',
        "recommendation": 'Enable **encryption at rest** for all EFS file systems and prefer **customer-managed KMS keys** for control, rotation, and audit. Apply **least privilege** to key policies and separate key management duties. *For existing unencrypted data*, migrate to a new encrypted file system. Enforce creation policies (IAM/SCP) to prevent non-encrypted deployments.'
    },
    'efs_have_backup_enabled': {
        "title": 'EFS file system has backup enabled',
        "severity": 'Medium',
        "description": '**Amazon EFS file systems** are assessed for automated backups configured via the `backup policy`. The finding highlights file systems where backups are not enabled or are being disabled.',
        "service": 'efs',
        "recommendation": 'Enable automated EFS backups by setting the file system `backup policy` to `ENABLED` and applying defense-in-depth:\n- Schedule frequent jobs with tiered retention\n- Use immutable vaults and cross-Region copies\n- Restrict delete/restore via **least privilege** and **separation of duties**\n- Regularly test restores and document DR objectives'
    },
    'efs_mount_target_not_publicly_accessible': {
        "title": 'EFS file system has no publicly accessible mount targets',
        "severity": 'Medium',
        "description": '**EFS mount targets** associated with VPC subnets that auto-assign public IPv4 addresses (`mapPublicIpOnLaunch=true`) are identified per file system.\n\nThe evaluation focuses on the subnet attribute linked to each mount target.',
        "service": 'efs',
        "recommendation": 'Place mount targets in **private subnets** that do not auto-assign public IPs (`mapPublicIpOnLaunch=false`). Apply **least privilege**: restrict NFS via security groups to known sources, avoid Internet routes, and use **defense in depth** with NACLs. Prefer private connectivity (VPN/Direct Connect or peering) for access.'
    },
    'efs_multi_az_enabled': {
        "title": 'EFS file system is Multi-AZ with more than one mount target',
        "severity": 'Medium',
        "description": '**Amazon EFS** file systems are assessed for **multi-AZ resilience**: Regional type (no `availability_zone_id`) with mount targets in more than one Availability Zone. Single-AZ (One Zone) or Regional with only one mount target is identified for attention.',
        "service": 'efs',
        "recommendation": 'Use **Regional EFS** and create mount targets in each required **Availability Zone** to remove single points of failure and keep clients local to their AZ. Avoid One Zone for critical data. Periodically review mount target distribution to uphold **high availability** and **fault tolerance**.'
    },
    'efs_not_publicly_accessible': {
        "title": 'EFS file system policy does not allow access to any client within the VPC',
        "severity": 'Medium',
        "description": '**Amazon EFS** file system policy is assessed for **public or VPC-wide access**. Policies with broad `Principal` values or that permit any client in the VPC without the `elasticfilesystem:AccessedViaMountTarget` condition are identified.\n\n*An absent or empty policy is treated as open to VPC clients.*',
        "service": 'efs',
        "recommendation": 'Apply **least privilege** to EFS resource policies:\n- Avoid wildcard `Principal` or `*`\n- Require `elasticfilesystem:AccessedViaMountTarget=true`\n- Constrain with `aws:SourceVpc`, `aws:SourceAccount`, or org IDs\n- Use EFS access points per app/role\n- Enable EFS **Block Public Access** for defense in depth'
    },
    'eks_cluster_deletion_protection_enabled': {
        "title": 'EKS cluster has deletion protection enabled',
        "severity": 'High',
        "description": '**Amazon EKS clusters** have **deletion protection** enabled blocking cluster removal until protection is explicitly disabled.',
        "service": 'eks',
        "recommendation": 'Enable **deletion protection** on critical clusters (`deletionProtection=true`). Enforce **least privilege** so only narrowly scoped roles can disable or delete clusters. Require **change control** with approvals and **separation of duties**, and apply guardrails to prevent broad delete permissions.'
    },
    'eks_cluster_kms_cmk_encryption_in_secrets_enabled': {
        "title": 'EKS cluster has Kubernetes secrets encryption enabled',
        "severity": 'Medium',
        "description": '**Amazon EKS** clusters configure **AWS KMS envelope encryption** so Kubernetes **Secrets** are stored in etcd as ciphertext at rest.',
        "service": 'eks',
        "recommendation": 'Enable cluster-level secrets encryption with **AWS KMS** and prefer a **customer managed KMS key** for control and rotation. Apply **least privilege** to key policies and cluster roles, monitor key usage, and combine with strict **RBAC** to limit who can read or create secrets as part of **defense in depth**.'
    },
    'eks_cluster_network_policy_enabled': {
        "title": 'EKS cluster has network policy enabled',
        "severity": 'High',
        "description": '**Amazon EKS clusters** are evaluated for **pod-level network isolation** via Kubernetes `NetworkPolicy`, indicating whether traffic between pods and namespaces is restricted according to defined rules.',
        "service": 'eks',
        "recommendation": 'Enforce **least privilege** `NetworkPolicy` with a `default-deny` for ingress and egress, then explicitly allow required flows by labels and namespaces. Apply **defense in depth** with security groups for pods and private access, and continuously test and monitor policy effectiveness.'
    },
    'eks_cluster_not_publicly_accessible': {
        "title": 'EKS cluster endpoint is not publicly accessible from 0.0.0.0/0',
        "severity": 'High',
        "description": '**Amazon EKS** cluster API server endpoint is evaluated for **unrestricted Internet access**, specifically when the public endpoint permits connections from `0.0.0.0/0` instead of private access or limited CIDR ranges.',
        "service": 'eks',
        "recommendation": 'Prefer **private endpoint access** and avoid broad exposure. *If public access is required*, restrict to trusted admin CIDRs (not `0.0.0.0/0`), reach the API via **VPN/Direct Connect or bastions**, and enforce **least privilege** with IAM/RBAC. Apply **defense in depth** through network segmentation and continuous monitoring.'
    },
    'eks_cluster_private_nodes_enabled': {
        "title": 'EKS cluster has private endpoint access enabled',
        "severity": 'High',
        "description": "**Amazon EKS cluster** has **private endpoint access** enabled for the **Kubernetes API server**, allowing control plane traffic to use a VPC-resolved private endpoint.\n\nThe check evaluates the cluster's `endpointPrivateAccess` setting.",
        "service": 'eks',
        "recommendation": 'Enable **private endpoint access** and disable or tightly restrict the public endpoint.\n\nRequire administration from private networks, enforce **least privilege** with IAM/RBAC, and apply **defense in depth** via segmentation and logging. *If external access is needed*, allow only specific CIDRs and monitor API activity.'
    },
    'eks_cluster_uses_a_supported_version': {
        "title": 'EKS cluster uses a supported Kubernetes version',
        "severity": 'High',
        "description": "Amazon EKS clusters use a **supported Kubernetes version** at or above the defined baseline (e.g., `1.28+`). The evaluation compares each cluster's Kubernetes minor version to the minimum supported level and highlights clusters running below that baseline.",
        "service": 'eks',
        "recommendation": 'Adopt a **version management policy**: keep clusters on a supported minor version, schedule regular upgrades, and test workloads for API deprecations. Upgrade nodes and add-ons with the control plane. Track EKS releases, automate drift alerts, and favor **defense in depth** over deprecated features.'
    },
    'eks_control_plane_logging_all_types_enabled': {
        "title": 'EKS cluster has control plane logging enabled for api, audit, authenticator, controllerManager, and scheduler',
        "severity": 'Medium',
        "description": '**Amazon EKS clusters** are evaluated for **control plane logging** coverage of required types: `api`, `audit`, `authenticator`, `controllerManager`, `scheduler`.\n\nThe finding identifies clusters where any of these log types are not configured.',
        "service": 'eks',
        "recommendation": 'Enable and standardize **EKS control plane logging** for all required types `["api","audit","authenticator","controllerManager","scheduler"]`.\n\nApply least privilege to log access, set retention and alerts, and centralize analysis to support defense in depth, rapid detection, and reliable forensics.'
    },
    'elasticache_cluster_uses_public_subnet': {
        "title": 'ElastiCache cluster is not using public subnets',
        "severity": 'Medium',
        "description": '**ElastiCache resources** (Redis nodes and Memcached clusters) are assessed for placement in **public subnets**.\n\nThe finding identifies cache subnet groups that include subnets configured with Internet routing instead of private-only subnets.',
        "service": 'elasticache',
        "recommendation": 'Place caches in **private subnets** only and ensure route tables lack Internet egress. Apply **least privilege** with tight **security groups** limited to required ports and trusted sources.\n\nFor external access, use **VPC peering**, **VPN**, or **PrivateLink**. Enable encryption in transit and Redis `AUTH` for layered controls.'
    },
    'elasticache_redis_cluster_auto_minor_version_upgrades': {
        "title": 'ElastiCache Redis cache cluster has automatic minor version upgrades enabled',
        "severity": 'High',
        "description": '**ElastiCache for Redis** replication groups are configured to apply **automatic minor engine upgrades** using `AutoMinorVersionUpgrade`',
        "service": 'elasticache',
        "recommendation": 'Enable `AutoMinorVersionUpgrade` for Redis replication groups and govern updates with a maintenance window. Apply **patch management** and **defense in depth**: validate in staging, keep recent backups, use Multi-AZ for resilience, and monitor release notes to ensure timely, low-impact updates.'
    },
    'elasticache_redis_cluster_automatic_failover_enabled': {
        "title": 'ElastiCache Redis cluster has automatic failover enabled',
        "severity": 'Medium',
        "description": '**Amazon ElastiCache (Redis OSS) replication groups** have **automatic failover** set to `enabled`, allowing a replica to be promoted when the primary becomes unavailable',
        "service": 'elasticache',
        "recommendation": 'Enable **automatic failover** with **Multi-AZ**, keeping at least one replica per shard in a different AZ. Regularly *test failover* and monitor replication lag.\n\nArchitect clients for resilience with retries and backoff to tolerate brief role changes, aligning with **fault tolerance** and **defense in depth**.'
    },
    'elasticache_redis_cluster_backup_enabled': {
        "title": 'ElastiCache Redis cache cluster has automated snapshot backups enabled with retention of at least 7 days',
        "severity": 'High',
        "description": 'Amazon ElastiCache Redis replication groups have **automated snapshot backups** enabled with a **retention period** of at least `7` days.\n\nThe evaluation focuses on whether backups are enabled and the configured retention meets the minimum threshold.',
        "service": 'elasticache',
        "recommendation": 'Enable **automated backups** and set **retention** to meet RPO/RTO (typically  `7` days).\n- Define a consistent `snapshot window`\n- Test restores regularly\n- Protect backup storage with **least privilege** and immutability\n- Monitor backup status for failures\n- Apply **defense in depth** with replicas/Multi-AZ'
    },
    'elasticache_redis_cluster_in_transit_encryption_enabled': {
        "title": 'ElastiCache Redis cache cluster has in-transit encryption enabled',
        "severity": 'Medium',
        "description": '**ElastiCache for Redis** replication groups have **in-transit encryption (TLS)** enabled for client and inter-node traffic (`TransitEncryptionEnabled=true`).',
        "service": 'elasticache',
        "recommendation": 'Enable **TLS** by setting `TransitEncryptionEnabled=true` and enforce a strict mode (require TLS 1.2+).\n\nEnsure clients validate certificates, restrict network paths, and pair with **least privilege** plus Redis AUTH/RBAC for defense in depth.'
    },
    'elasticache_redis_cluster_multi_az_enabled': {
        "title": 'ElastiCache Redis replication group has Multi-AZ enabled',
        "severity": 'Medium',
        "description": '**ElastiCache for Redis replication groups** have **Multi-AZ automatic failover** enabled, distributing primary and replicas across distinct Availability Zones',
        "service": 'elasticache',
        "recommendation": 'Enable **Multi-AZ with automatic failover** (`MultiAZ: enabled`) on Redis replication groups and place replicas in separate AZs. Use clients that follow primary/reader endpoints, monitor replication lag, and regularly test failover. Pair with snapshots for recovery; this enforces high **availability** and **resilience**.'
    },
    'elasticache_redis_cluster_rest_encryption_enabled': {
        "title": 'ElastiCache Redis cache cluster has at rest encryption enabled',
        "severity": 'Medium',
        "description": '**ElastiCache for Redis replication groups** are evaluated for **encryption at rest** of on-disk cache data and backups. The finding pinpoints groups where this protection is not enabled.',
        "service": 'elasticache',
        "recommendation": 'Enable **encryption at rest** on all Redis replication groups. Use **customer-managed KMS keys**, apply least-privilege access to keys, and audit key usage. Plan a controlled migration since at-rest encryption is enabled at creation (backup, restore, replace). Pair with **in-transit encryption** and authentication for defense in depth.'
    },
    'elasticache_redis_replication_group_auth_enabled': {
        "title": 'ElastiCache Redis replication group with engine version < 6.0 has Redis OSS AUTH enabled',
        "severity": 'Medium',
        "description": 'Amazon ElastiCache Redis replication groups running versions prior to `6.0` are evaluated for the use of **AUTH tokens**. For `6.0+`, the finding indicates **ACL/RBAC** configuration should be reviewed instead of token-based AUTH.',
        "service": 'elasticache',
        "recommendation": 'Apply defense in depth:\n- For versions < `6.0`, enable **AUTH** with strong, rotated tokens and require in-transit encryption.\n- For `6.0+`, prefer **RBAC/ACLs** with least-privilege, deny-by-default roles.\n- Restrict network access to trusted sources and audit access regularly.'
    },
    'elasticbeanstalk_environment_cloudwatch_logging_enabled': {
        "title": 'Elastic Beanstalk environment streams logs to CloudWatch Logs',
        "severity": 'High',
        "description": '**Elastic Beanstalk environments** are configured to stream instance and proxy logs to **Amazon CloudWatch Logs** via the `StreamLogs` setting',
        "service": 'elasticbeanstalk',
        "recommendation": 'Enable streaming to **CloudWatch Logs**. Set sensible retention, avoid deletion on termination, and restrict access with least-privilege IAM. Add metric filters and alerts for early detection, and retain archives to support **forensics**, **accountability**, and **defense in depth**.'
    },
    'elasticbeanstalk_environment_enhanced_health_reporting': {
        "title": 'Elastic Beanstalk environment has enhanced health reporting enabled',
        "severity": 'Low',
        "description": '**Elastic Beanstalk environments** have health reporting set to `enhanced` instead of basic.',
        "service": 'elasticbeanstalk',
        "recommendation": 'Set health reporting to `enhanced` for all environments and make it a security baseline. Connect health signals to alerts for rapid response. Apply **least privilege** to required roles and use **defense in depth** with auto-healing, alarms, and runbooks to prevent prolonged degradation.'
    },
    'elasticbeanstalk_environment_managed_updates_enabled': {
        "title": 'Elastic Beanstalk environment has managed platform updates enabled',
        "severity": 'High',
        "description": '**Elastic Beanstalk environments** with **managed platform updates** enabled (`ManagedActionsEnabled: true`) automatically apply platform patch/minor updates during a scheduled maintenance window.',
        "service": 'elasticbeanstalk',
        "recommendation": 'Enable **managed platform updates** with a set maintenance window and choose an update level (`patch` or `minor`). Ensure **enhanced health** is on and the update role follows **least privilege**. Validate in staging, roll out gradually, and stagger windows across environments to strengthen **defense in depth** and resilience.'
    },
    'elb_connection_draining_enabled': {
        "title": 'Classic Load Balancer has connection draining enabled',
        "severity": 'Medium',
        "description": '**Classic Load Balancer** has **connection draining** enabled, so deregistering or unhealthy instances stop receiving new requests while existing connections are allowed to complete within the configured drain window.',
        "service": 'elb',
        "recommendation": 'Enable **connection draining** on all Classic Load Balancers and set a drain interval aligned to typical request latency. Coordinate autoscaling and deployments to allow graceful instance shutdowns. Monitor errors and retries to validate behavior and adjust the `timeout` conservatively to protect **availability** and **integrity**.'
    },
    'elb_cross_zone_load_balancing_enabled': {
        "title": 'Classic Load Balancer has cross-zone load balancing enabled',
        "severity": 'Medium',
        "description": 'Classic Load Balancer with **cross-zone load balancing** distributes requests across registered targets in all enabled Availability Zones.\n\nThis evaluates whether that setting is `enabled`, instead of restricting distribution to targets within only the same zone.',
        "service": 'elb',
        "recommendation": 'Set `cross-zone load balancing` to `enabled` on Classic Load Balancers and use at least two AZs.\n\nBalance capacity per AZ, enforce robust health checks with autoscaling, and design for **high availability** so load remains evenly distributed during demand spikes or partial AZ outages.'
    },
    'elb_desync_mitigation_mode': {
        "title": 'Classic Load Balancer desync mitigation mode is defensive or strictest',
        "severity": 'Medium',
        "description": '**Classic Load Balancer** `desync_mitigation_mode` is evaluated to determine whether it is configured as **`defensive`** or **`strictest`**. Any other mode (such as `monitor`) is identified for attention.',
        "service": 'elb',
        "recommendation": 'Set CLB desync mitigation to **`defensive`** or, where compatible, **`strictest`**. Validate in staging to avoid client breakage. Apply **defense in depth**: enforce strict header handling, pair with WAF controls, and monitor non-compliant request indicators.'
    },
    'elb_insecure_ssl_ciphers': {
        "title": 'Elastic Load Balancer HTTPS listeners, if present, use the ELBSecurityPolicy-TLS-1-2-2017-01 policy',
        "severity": 'Medium',
        "description": 'Elastic Load Balancer HTTPS listeners are assessed for use of a **strong TLS policy**. Listeners associated with `ELBSecurityPolicy-TLS-1-2-2017-01` are considered to negotiate only modern protocols and ciphers, avoiding legacy SSL/TLS and weak suites.',
        "service": 'elb',
        "recommendation": 'Standardize on ELB policies enforcing **TLS 1.2+** with modern AEAD ciphers; disable legacy protocols and weak suites. Enable server cipher order, retire outdated policies, and review regularly for crypto agility. Validate client compatibility, use strong certificates, and monitor negotiation results.'
    },
    'elb_internet_facing': {
        "title": 'Elastic Load Balancer is not internet-facing',
        "severity": 'Medium',
        "description": 'Elastic Load Balancers are evaluated for the `scheme` to determine whether they are **internet-facing** or internal, indicating if the endpoint is publicly reachable via a public DNS name.',
        "service": 'elb',
        "recommendation": 'Use `internal` load balancers for private services and restrict exposure with **security groups**, subnets, and allowlists. For public endpoints, apply **defense in depth**: associate an **AWS WAF** web ACL (*when supported*), enforce **TLS**, least-privilege network rules, and consider **Shield** or rate limiting. Regularly review necessity of public access.'
    },
    'elb_is_in_multiple_az': {
        "title": 'Classic Load Balancer is in multiple Availability Zones',
        "severity": 'Medium',
        "description": '**Classic Load Balancer** spans at least the configured number of **Availability Zones**.\n\nThe evaluation identifies load balancers enabled in fewer AZs than the specified minimum.',
        "service": 'elb',
        "recommendation": 'Design for **multi-AZ high availability**:\n- Enable at least `2` AZs per load balancer\n- Distribute targets evenly and use Auto Scaling across AZs\n- Enable **cross-zone load balancing** to smooth imbalances\n- Regularly test failover and health thresholds\n\nApply **fault isolation** and **defense in depth** principles.'
    },
    'elb_logging_enabled': {
        "title": 'Elastic Load Balancer has access logs to S3 configured',
        "severity": 'Medium',
        "description": '**Elastic Load Balancers** have **access logs** configured to deliver request metadata (client IPs, paths, status, TLS details) to **Amazon S3**',
        "service": 'elb',
        "recommendation": 'Enable **access logs** to Amazon S3 (`access_logs.s3.enabled=true`). Apply **least privilege** bucket policies, encrypt objects, and restrict read access. Define lifecycle retention and centralize analysis. Monitor for delivery failures and alert on anomalies. Standardize across all load balancers via IaC as part of **defense in depth**.'
    },
    'elb_ssl_listeners': {
        "title": 'Elastic Load Balancer has only HTTPS or SSL listeners',
        "severity": 'Medium',
        "description": '**Elastic Load Balancers** are assessed for client-facing listener protocols. Only `HTTPS` or `SSL` are considered encrypted; any `HTTP` or `TCP` listener indicates plaintext between clients and the load balancer.',
        "service": 'elb',
        "recommendation": 'Enforce **encryption in transit** by using only `HTTPS`/`TLS` listeners. Redirect `HTTP` to `HTTPS` and retire plaintext listeners. Use trusted certificates (e.g., ACM) and modern TLS policies; align with **zero trust** and **defense in depth**. *If needed*, use end-to-end TLS to targets and monitor certificate health.'
    },
    'elb_ssl_listeners_use_acm_certificate': {
        "title": 'Classic Load Balancer HTTPS/SSL listeners use ACM-issued certificates',
        "severity": 'Medium',
        "description": 'Classic Load Balancer HTTPS/SSL listeners use **AWS Certificate Manager** certificates that are **Amazon-issued** (certificate type `AMAZON_ISSUED`).',
        "service": 'elb',
        "recommendation": 'Standardize on **Amazon-issued ACM certificates** for CLB HTTPS/SSL listeners to ensure managed validation and **automatic renewal**.\n\nApply **least privilege** to certificate operations, automate rotation, and monitor certificate health as part of **defense in depth**.'
    },
    'elbv2_cross_zone_load_balancing_enabled': {
        "title": 'ELBv2 Network or Gateway Load Balancer has cross-zone load balancing enabled',
        "severity": 'Medium',
        "description": '**Network and Gateway Load Balancers** have **cross-zone load balancing** enabled (`load_balancing.cross_zone.enabled`), so each node distributes requests to targets in all enabled Availability Zones rather than only its own.',
        "service": 'elbv2',
        "recommendation": 'Enable **cross-zone load balancing** to spread load across zones and design for AZ redundancy.\n\n- Balance capacity per AZ and use health-based routing\n- Avoid single-AZ dependencies and sticky designs\n- Monitor zonal health to sustain **fault tolerance**'
    },
    'elbv2_deletion_protection': {
        "title": 'ELBv2 load balancer has deletion protection enabled',
        "severity": 'Medium',
        "description": '**ELBv2 load balancers** with **deletion protection** (`deletion_protection.enabled`) are resistant to deletion through standard APIs.\n\nThe assessment determines whether this attribute is enabled on each load balancer.',
        "service": 'elbv2',
        "recommendation": 'Enable **deletion protection** for production and other critical load balancers.\n\nEnforce **least privilege** to restrict delete actions, apply governance (tags and policy guardrails) for protected assets, and require **change control** with approvals. *For pipelines*, add checks that block deletion of protected resources.'
    },
    'elbv2_desync_mitigation_mode': {
        "title": 'Application Load Balancer has desync mitigation mode set to strictest or defensive, or drops invalid header fields',
        "severity": 'Medium',
        "description": '**Application Load Balancer** settings are reviewed for **HTTP desync protections**. It evaluates `routing.http.desync_mitigation_mode` for `strictest` or `defensive`; when neither is configured, it checks `routing.http.drop_invalid_header_fields.enabled` is `true` as a compensating control.',
        "service": 'elbv2',
        "recommendation": 'Set ALBs to `desync_mitigation_mode`=`strictest` (*or* `defensive` if compatibility is required) and keep `routing.http.drop_invalid_header_fields.enabled`=`true`.\n\nApply **defense in depth**: validate RFC-compliant requests, roll out changes gradually with monitoring, and enforce **least privilege** on downstream services.'
    },
    'elbv2_insecure_ssl_ciphers': {
        "title": 'ELBv2 load balancer uses a secure SSL policy on HTTPS listeners',
        "severity": 'Medium',
        "description": '**ELBv2 HTTPS listeners** are assessed for use of **strong TLS policies**. Listeners whose `ssl_policy` is not in the approved set (TLS 1.2/1.3-focused policies) may include weak protocols or ciphers.',
        "service": 'elbv2',
        "recommendation": 'Enforce **modern TLS** on load balancer listeners:\n- Use AWS recommended policies like `ELBSecurityPolicy-TLS13-1-2-2021-06`\n- Disable TLS 1.0/1.1 and weak ciphers; prefer suites with **forward secrecy**\n- Periodically review and update policies\n\nApply **defense in depth** with strict client access and **least privilege** for changes.'
    },
    'elbv2_internet_facing': {
        "title": 'Application Load Balancer is not publicly accessible (no inbound TCP from 0.0.0.0/0 or ::/0)',
        "severity": 'Medium',
        "description": '**ELBv2 Application Load Balancers** configured as `internet-facing` are assessed for exposure by reviewing attached **security groups**.\n\nInbound TCP rules that allow `0.0.0.0/0` or `::/0` indicate unrestricted internet reachability.',
        "service": 'elbv2',
        "recommendation": 'Enforce **least privilege** on security groups: avoid `0.0.0.0/0`; allow only trusted CIDRs or upstream services.\n\nUse an `internal` load balancer for non-public apps.\n\nFor public endpoints, layer **WAF** rules, strict TLS, and rate limiting; consider **CloudFront/Shield** for defense in depth and reduced direct exposure.'
    },
    'elbv2_is_in_multiple_az': {
        "title": 'ELBv2 load balancer is configured across multiple Availability Zones',
        "severity": 'Medium',
        "description": 'ELBv2 load balancers (Application, Network, or Gateway) are assessed for distribution across multiple **Availability Zones**. The finding indicates whether each load balancer spans at least the configured minimum number of AZs (default `2`).',
        "service": 'elbv2',
        "recommendation": 'Operate each load balancer across at least **two AZs** and ensure every enabled AZ has healthy, scaled targets.\n- Distribute capacity per AZ; use autoscaling\n- Keep health checks effective\n- Consider cross-zone load balancing to absorb bursts\n- Regularly test failover'
    },
    'elbv2_listeners_underneath': {
        "title": 'ELBv2 load balancer has at least one listener',
        "severity": 'Medium',
        "description": '**ELBv2 load balancer** requires at least one **listener** (protocol and port) to accept client connections and route requests to target groups. The finding indicates whether listeners are defined on the load balancer.',
        "service": 'elbv2',
        "recommendation": 'Define at least one listener per load balancer. Prefer **HTTPS** on `443` to protect data in transit, and expose only required ports. Apply **least privilege** by limiting protocols and rules to intended traffic, and set an explicit default action to avoid unintended routing.'
    },
    'elbv2_logging_enabled': {
        "title": 'ELBv2 Application Load Balancer has access logs to S3 configured',
        "severity": 'Medium',
        "description": '**ELBv2 Application Load Balancers** are evaluated for **access logging** enabled to Amazon S3, capturing request details such as timestamps, client IPs, paths, and response codes.',
        "service": 'elbv2',
        "recommendation": 'Enable **ALB access logging** to a dedicated, encrypted S3 bucket. Apply **least privilege** to the bucket for delivery and readers, set lifecycle policies for retention, and consider `Object Lock` to deter tampering. Centralize logs in a **SIEM** and alert on anomalies as part of **defense in depth**.'
    },
    'elbv2_nlb_tls_termination_enabled': {
        "title": 'ELBv2 Network Load Balancer has TLS termination enabled',
        "severity": 'Medium',
        "description": '**Network Load Balancers** with listeners using the `TLS` protocol indicate **TLS termination** at the load balancer. The evaluation identifies NLBs that have at least one `TLS` listener versus those using plain `TCP`/`UDP` or deferring encryption to targets.',
        "service": 'elbv2',
        "recommendation": 'Enable **TLS listeners** to terminate client encryption at the NLB and enforce centralized, modern cipher policies and certificate rotation. Apply **defense in depth** by re-encrypting to targets when needed, limit backend access to the NLB, and automate certificate lifecycle with secure storage and monitoring for deprecated protocols.'
    },
    'elbv2_ssl_listeners': {
        "title": 'ELBv2 Application Load Balancer listeners use HTTPS or redirect HTTP to HTTPS',
        "severity": 'Medium',
        "description": '**Application Load Balancer listeners** are assessed for **encrypted ingress**: either only `HTTPS` listeners are present, or any `HTTP` listener redirects to `HTTPS`.',
        "service": 'elbv2',
        "recommendation": 'Enforce **TLS everywhere**: use `HTTPS` listeners and make all `HTTP` listeners redirect to `HTTPS` only. Do not forward plaintext. Apply **defense in depth** with strong TLS policies and managed certificates, and consider `HSTS` to prevent users from reaching `http`.'
    },
    'elbv2_waf_acl_attached': {
        "title": 'Application Load Balancer has a WAF Web ACL attached',
        "severity": 'Medium',
        "description": 'Application Load Balancers are evaluated for an associated **AWS WAF web ACL** that governs HTTP(S) requests. The evaluation detects ALBs missing a web ACL and recognizes associations from **WAFv2** or regional **WAF Classic**.',
        "service": 'elbv2',
        "recommendation": 'Associate a **WAF web ACL** with each ALB as **defense in depth**. Use managed and custom rules, IP reputation lists, and rate limiting to block attacks. Continuously tune policies and monitor logs. *Apply least privilege* by scoping rules to required paths, methods, and sources.'
    },
    'emr_cluster_account_public_block_enabled': {
        "title": 'EMR account has Block Public Access enabled',
        "severity": 'High',
        "description": 'Amazon EMR account-level **Block Public Access** configuration is assessed per Region. When `BlockPublicSecurityGroupRules` is enabled, clusters cannot use security groups that allow inbound public sources (`0.0.0.0/0`, `::/0`) except on permitted ports.',
        "service": 'emr',
        "recommendation": 'Keep EMR **Block Public Access** enabled and minimize exceptions; allow only required ports and restrict sources.\n\nApply **least privilege** on security groups, place clusters in private subnets, and use bastion hosts or Session Manager. Combine with **VPC** controls and monitoring for **defense in depth**.'
    },
    'emr_cluster_master_nodes_no_public_ip': {
        "title": 'EMR Cluster without Public IP.',
        "severity": 'Medium',
        "description": '**Amazon EMR clusters** in non-terminated states are assessed for **public IP assignment** on cluster nodes (primary and workers). The finding identifies clusters whose instances are reachable via public IPs rather than private VPC addresses.',
        "service": 'emr',
        "recommendation": 'Run EMR in **private subnets** without public IPs. Use **VPC endpoints** for AWS services and **NAT** only when needed. Enforce **least privilege** security groups, avoid `0.0.0.0/0`, and prefer **SSM** or a bastion for admin access. Keep **EMR block public access** enabled and favor **private connectivity** for external dependencies.'
    },
    'emr_cluster_publicly_accesible': {
        "title": 'EMR cluster is not publicly accessible',
        "severity": 'Medium',
        "description": '**Amazon EMR clusters** are assessed for **public network exposure** by examining master and core/task node security groups for inbound rules that allow any source (`0.0.0.0/0` or `::/0`).\n\nOnly active clusters are considered, and findings identify exposure via the specific security groups attached to the cluster nodes.',
        "service": 'emr',
        "recommendation": 'Apply **least privilege** and **defense in depth**:\n- Place clusters in private subnets; avoid public IPs\n- Deny `0.0.0.0/0` and `::/0` in node security groups; allow trusted CIDRs only\n- Keep EMR **Block Public Access** enabled with minimal exceptions\n- Use **bastion/SSM**, private connectivity, and logging for hardened access'
    },
    'eventbridge_bus_cross_account_access': {
        "title": 'AWS EventBridge event bus does not allow cross-account access',
        "severity": 'High',
        "description": '**EventBridge event bus** has a **resource policy** that grants **cross-account event delivery** to principals outside the account, including broad or public access.\n\nFocus is on buses whose policies permit external accounts to send events.',
        "service": 'eventbridge',
        "recommendation": 'Apply **least privilege** on the event bus resource policy: allow only specific account IDs or org scope (e.g., `aws:PrincipalOrgID`) and avoid wildcard `Principal` or `*`.\n\nConstrain rules to trusted senders using the `account` field and vetted sources, and add monitoring/throttling for **defense in depth**.'
    },
    'eventbridge_bus_exposed': {
        "title": 'AWS EventBridge event bus policy does not allow public access',
        "severity": 'High',
        "description": 'EventBridge event bus resource policy is evaluated for **public access**, such as a `Principal: "*"` or overly broad conditions that allow any AWS account to publish events or manage rules on the bus.',
        "service": 'eventbridge',
        "recommendation": 'Apply **least privilege** resource policies: limit principals to specific accounts or your organization, and constrain actions and event attributes (e.g., `source`, `detail-type`). Avoid `Principal: "*"`.\n\nUse **defense in depth** with rule patterns that include the expected `account`. Monitor policy changes and bus activity.'
    },
    'eventbridge_global_endpoint_event_replication_enabled': {
        "title": 'EventBridge global endpoint has event replication enabled',
        "severity": 'Medium',
        "description": '**EventBridge global endpoints** are configured with **event replication** `ENABLED` (not `DISABLED`) so custom events are replicated to both the primary and secondary Regions.',
        "service": 'eventbridge',
        "recommendation": 'Turn on **event replication** for global endpoints to ensure Regional resilience. Keep event buses, rules, and targets aligned across Regions. Use a dedicated IAM role with **least privilege** for replication. Design consumers for **idempotency** with unique IDs. Regularly test failover and monitor health as part of **defense in depth**.'
    },
    'eventbridge_schema_registry_cross_account_access': {
        "title": 'AWS EventBridge schema registry does not allow cross-account access',
        "severity": 'High',
        "description": '**EventBridge schema registry** resource policies are assessed for **cross-account access**. It identifies statements that grant external or public principals (e.g., `Principal: *` or other accounts) permissions to interact with the registry and its schemas.',
        "service": 'eventbridge',
        "recommendation": 'Apply **least privilege** to registry resource policies:\n- Avoid public principals like `Principal: *`\n- Allow only trusted account ARNs or org IDs\n- Grant minimal actions, prefer read-only\n- Use **separation of duties** and log changes\n\n*If cross-account is needed*, scope tightly and review often.'
    },
    'firehose_stream_encrypted_at_rest': {
        "title": 'Kinesis Data Firehose delivery stream is encrypted at rest',
        "severity": 'Medium',
        "description": '**Amazon Data Firehose** delivery streams must enable **server-side encryption at rest** with AWS KMS regardless of the source type. Encryption of upstream sources such as **Kinesis Data Streams** or **MSK** does not replace the need to protect the delivery stream itself.',
        "service": 'firehose',
        "recommendation": 'Enable **server-side encryption** for Firehose with AWS KMS. Prefer **customer managed keys** (`CMEK`) to enforce **least privilege**, rotation, and auditing. Ensure upstream **Kinesis** sources are encrypted and confirm MSK defaults meet policy. Monitor KMS health signals and deny writes without encryption. Apply **defense in depth** at destinations.'
    },
    'fms_policy_compliant': {
        "title": 'All AWS FMS policies in the admin account are compliant for all accounts',
        "severity": 'Medium',
        "description": "**Firewall Manager** policies in the administrator account are evaluated for organization-wide compliance. The assessment reviews each policy's account-level status and flags entries marked `NON_COMPLIANT` or unset. It also identifies when no effective policies exist within the administrator scope.",
        "service": 'fms',
        "recommendation": 'Maintain centralized enforcement with **Firewall Manager**: define mandatory policies for all relevant accounts/resources, enable automatic remediation where appropriate, and continuously monitor compliance. Apply **least privilege** and **defense in depth** by standardizing web, network, and DNS protections and alerting on drift.'
    },
    'fsx_file_system_copy_tags_to_backups_enabled': {
        "title": 'FSx file system has copy tags to backups enabled',
        "severity": 'Low',
        "description": '**Amazon FSx file systems** are evaluated for whether they copy **resource tags** to their **backups** via the `copy_tags_to_backups` setting.',
        "service": 'fsx',
        "recommendation": 'Enable tag copying for FSx backups and standardize mandatory tags (owner, data classification, environment).\nMap **least privilege** and lifecycle policies to these tags, enforce with automation and guardrails, and regularly audit to prevent untagged or misclassified backups.'
    },
    'fsx_file_system_copy_tags_to_volumes_enabled': {
        "title": 'FSx file system has copy tags to volumes enabled',
        "severity": 'Low',
        "description": "**Amazon FSx file systems** are configured to **copy tags to volumes** via `copy_tags_to_volumes`.\n\nIdentifies file systems where volume resources will not inherit the file system's tags.",
        "service": 'fsx',
        "recommendation": 'Enable `copy_tags_to_volumes` and adopt a **mandatory tagging policy** (owner, environment, data class). Apply **least privilege/ABAC** using tags and integrate tags into backup, retention, and monitoring workflows to enforce **defense in depth**.'
    },
    'fsx_windows_file_system_multi_az_enabled': {
        "title": 'FSx Windows file system is configured for Multi-AZ deployment',
        "severity": 'Low',
        "description": '**FSx for Windows File Server** file systems are evaluated for **Multi-AZ deployment**, determined when `SubnetIds` include more than one subnet in different Availability Zones.',
        "service": 'fsx',
        "recommendation": 'Prefer `MULTI_AZ_1` for production to uphold **high availability** and avoid AZ-level single points of failure. Apply **resilience** and **defense in depth**: design to tolerate AZ loss, capacity-plan for failover, and test failover regularly. *If Single-AZ is unavoidable*, limit to noncritical or app-replicated workloads and keep frequent, verified backups.'
    },
    'glacier_vaults_policy_public_access': {
        "title": 'S3 Glacier vault has no policy or its policy does not allow access to everyone',
        "severity": 'Critical',
        "description": "**Glacier vault** access policy is evaluated for exposure to **public principals**. The finding highlights `Allow` statements that grant access to `Principal: '*'` (including wildcard forms), and notes when a vault lacks a policy.",
        "service": 'glacier',
        "recommendation": "Enforce **least privilege** on vault policies: restrict to specific AWS accounts or roles, avoid `Principal: '*'`, and grant only necessary actions. Apply **defense in depth** with **Vault Lock** for immutable retention and continuous review and monitoring of access to prevent broad or unintended exposure."
    },
    'glue_data_catalogs_connection_passwords_encryption_enabled': {
        "title": 'Glue data catalog connection password is encrypted with a KMS key',
        "severity": 'High',
        "description": '**AWS Glue Data Catalog** settings for **connection password encryption** are evaluated to confirm an AWS KMS key is configured to encrypt passwords stored in connection properties.',
        "service": 'glue',
        "recommendation": 'Enable **connection password encryption** in the Data Catalog with a customer-managed KMS key.\n- Apply **least privilege** to the KMS key and Glue roles\n- Prefer keeping responses encrypted (`ReturnConnectionPasswordEncrypted`)\n- Rotate keys and monitor access for **defense in depth**'
    },
    'glue_data_catalogs_metadata_encryption_enabled': {
        "title": 'Glue Data Catalog metadata is encrypted with KMS',
        "severity": 'Medium',
        "description": '**AWS Glue Data Catalog** metadata is encrypted at rest when catalog settings use **SSE-KMS** with a KMS key.\n\nCatalogs that do not configure `SSE-KMS` for metadata are considered unencrypted.',
        "service": 'glue',
        "recommendation": 'Enable metadata encryption with **`SSE-KMS`**, preferably using a **customer-managed KMS key** for control and rotation.\n\nApply **least privilege** to KMS and catalog access, restrict who can change settings, and monitor key usage. Use **defense in depth** by encrypting related analytics assets consistently.'
    },
    'glue_data_catalogs_not_publicly_accessible': {
        "title": 'Glue Data Catalog is not publicly accessible via its resource policy',
        "severity": 'High',
        "description": '**AWS Glue Data Catalog** resource policies are assessed for configurations that expose the catalog to anyone, such as `Principal: *`, broad resource scopes, or permissive conditions.\n\nThe finding highlights catalogs made public through overly permissive resource-based access.',
        "service": 'glue',
        "recommendation": 'Enforce **least privilege** on catalog resource policies:\n- Avoid `Principal: *` and wildcards\n- Grant only required actions to explicit principals\n- Prefer identity-based access or Lake Formation for sharing\n- Limit scope with precise ARNs/conditions and monitor changes for **defense in depth**'
    },
    'glue_database_connections_ssl_enabled': {
        "title": 'Glue connection has SSL enabled',
        "severity": 'High',
        "description": '**AWS Glue connections** require **TLS/SSL** for JDBC when the `JDBC_ENFORCE_SSL` property is set to `true`.\n\nThis evaluates connection definitions to confirm SSL is enforced for traffic to external data stores.',
        "service": 'glue',
        "recommendation": 'Enforce **TLS** on all Glue connections (set `JDBC_ENFORCE_SSL=true`) and require encryption on target databases.\n\nApply **defense in depth**: validate certificates, restrict network exposure, prefer private connectivity, and use **least-privilege** credentials with rotation.'
    },
    'glue_development_endpoints_cloudwatch_logs_encryption_enabled': {
        "title": 'Glue development endpoint has CloudWatch Logs encryption enabled',
        "severity": 'Medium',
        "description": '**AWS Glue development endpoints** are assessed for an associated **security configuration** that enables **CloudWatch Logs encryption**. It confirms the endpoint references a configuration and that log encryption is not `DISABLED`.',
        "service": 'glue',
        "recommendation": 'Attach a **security configuration** to all development endpoints with **CloudWatch Logs encryption** enabled using a tightly scoped **KMS key**.\nApply **least privilege** to key and log access, rotate keys, and standardize configs via IaC to enforce **defense in depth**.'
    },
    'glue_development_endpoints_job_bookmark_encryption_enabled': {
        "title": 'Glue development endpoint has Job Bookmark encryption enabled',
        "severity": 'Medium',
        "description": '**AWS Glue development endpoints** are assessed for an attached **security configuration** where **job bookmark encryption** is enabled. Endpoints lacking a security configuration are also identified.',
        "service": 'glue',
        "recommendation": 'Attach a **security configuration** to each development endpoint and enable **job bookmark encryption** with a managed KMS key. Apply **least privilege** to S3 and KMS, rotate keys, and align logs and data stores with consistent encryption for **defense in depth**. Regularly audit endpoints for missing or outdated configurations.'
    },
    'glue_development_endpoints_s3_encryption_enabled': {
        "title": 'Glue development endpoint has S3 encryption enabled',
        "severity": 'Medium',
        "description": '**AWS Glue development endpoints** are evaluated for an attached **security configuration** with **S3 encryption**. Endpoints lacking a security configuration, or with `s3_encryption` set to `DISABLED`, are flagged by this check.',
        "service": 'glue',
        "recommendation": 'Attach a **Glue security configuration** to each dev endpoint with **S3 encryption** enabled; prefer `SSE-KMS` with customer-managed keys. Enforce **least privilege** on IAM and KMS key policies, and extend encryption to logs and bookmarks for **defense in depth**.'
    },
    'glue_etl_jobs_amazon_s3_encryption_enabled': {
        "title": 'Glue job has S3 encryption enabled',
        "severity": 'High',
        "description": '**AWS Glue ETL jobs** are validated to use **Amazon S3 at-rest encryption** (`SSE-S3` or `SSE-KMS`) when writing outputs, either through an attached security configuration or via job arguments. Jobs missing a security configuration or with S3 encryption disabled are identified.',
        "service": 'glue',
        "recommendation": 'Require **S3 encryption** for all Glue jobs via security configurations, preferring **SSE-KMS**. Apply **least privilege** to KMS keys, restrict key usage and rotate regularly. Enforce defense-in-depth with bucket policies that require encrypted writes, and monitor with key and S3 access logs.'
    },
    'glue_etl_jobs_cloudwatch_logs_encryption_enabled': {
        "title": 'Glue ETL job has CloudWatch Logs encryption enabled',
        "severity": 'Medium',
        "description": '**AWS Glue ETL jobs** are evaluated for a **security configuration** with **CloudWatch Logs encryption** (`SSE-KMS`) enabled. Jobs without a security configuration, or with CloudWatch Logs encryption set to `DISABLED`, are highlighted.',
        "service": 'glue',
        "recommendation": 'Enable **at-rest encryption** for Glue logs via a **security configuration** using customer-managed KMS keys. Apply **least privilege** to KMS and CloudWatch Logs, rotate keys, and require all jobs to attach an approved configuration. Embed this baseline in IaC for consistent, **defense-in-depth** coverage.'
    },
    'glue_etl_jobs_job_bookmark_encryption_enabled': {
        "title": 'Glue ETL job has Job bookmark encryption enabled',
        "severity": 'Medium',
        "description": '**AWS Glue ETL jobs** should link a **security configuration** with **job bookmark encryption** enabled. Bookmark encryption must not be `DISABLED` (e.g., use `CSE-KMS`). Jobs lacking a security configuration are treated as not protecting bookmark metadata.',
        "service": 'glue',
        "recommendation": 'Attach a **Glue security configuration** to every job and enable **job bookmark encryption** (e.g., `CSE-KMS`). Use **customer-managed KMS keys**, enforce **least privilege** on key usage, and rotate keys. For **defense in depth**, also encrypt **S3 temp data** and **CloudWatch logs** in the same configuration.'
    },
    'glue_etl_jobs_logging_enabled': {
        "title": 'Glue ETL job has continuous CloudWatch logging enabled',
        "severity": 'Medium',
        "description": '**AWS Glue jobs** are assessed for **continuous CloudWatch logging**, confirming that runtime events and outputs are sent to **CloudWatch Logs** via the `--enable-continuous-cloudwatch-log` configuration.',
        "service": 'glue',
        "recommendation": 'Enable **continuous logging** to **CloudWatch Logs** for all Glue jobs. Centralize logs with retention and KMS encryption, restrict read access, and alert on anomalies and failures. Apply **least privilege** to job roles and use **defense in depth** by correlating logs across services.'
    },
    'glue_ml_transform_encrypted_at_rest': {
        "title": 'Glue ML Transform is encrypted at rest',
        "severity": 'Medium',
        "description": '**AWS Glue ML transforms** are evaluated for **encryption at rest** of transform user data using **KMS keys**. The finding highlights transforms where encryption is not configured.',
        "service": 'glue',
        "recommendation": 'Enable **KMS-backed encryption at rest** for all ML transforms and prefer **customer-managed keys**.\n- Apply **least privilege** key policies and rotate keys\n- Enforce **defense in depth** with network and IAM controls\n- Monitor key usage and transform access with audit logs'
    },
    'guardduty_centrally_managed': {
        "title": 'GuardDuty detector is managed by an administrator account or is the administrator with member accounts',
        "severity": 'Medium',
        "description": "Amazon GuardDuty detectors are under **centralized management** when linked to a delegated administrator account, or when the detector's account serves as the **administrator** with associated member accounts.",
        "service": 'guardduty',
        "recommendation": 'Designate a **delegated administrator** (preferably via *AWS Organizations*) and enroll all accounts as **members**. Enable auto-enrollment for new accounts, standardize detector settings across required regions, and route findings to central monitoring. Apply **least privilege** and **separation of duties**.'
    },
    'guardduty_ec2_malware_protection_enabled': {
        "title": 'GuardDuty detector has Malware Protection for EC2 enabled',
        "severity": 'High',
        "description": '**GuardDuty detectors** with **Malware Protection for EC2** enabled perform agentless scans of EBS volumes attached to **EC2 instances** and container workloads. Scans can be triggered by suspicious activity or run on-demand to identify malicious files within restored volume snapshots.',
        "service": 'guardduty',
        "recommendation": 'Enable **Malware Protection for EC2** across all accounts and Regions under centralized administration. Apply **least privilege** to findings access, define scan scope with tags and minimize exclusions, and retain snapshots based on data sensitivity. Integrate alerts with IR/SIEM and pair with hardening and vulnerability scanning for **defense in depth**.'
    },
    'guardduty_eks_audit_log_enabled': {
        "title": 'GuardDuty detector has EKS Audit Log Monitoring enabled',
        "severity": 'High',
        "description": '**Amazon GuardDuty detectors** are evaluated for **EKS Audit Log Monitoring** (`EKS_AUDIT_LOGS`) being enabled to analyze Kubernetes audit activity from your **Amazon EKS** clusters.',
        "service": 'guardduty',
        "recommendation": 'Enable **EKS Audit Log Monitoring** on all detectors in every required Region, centrally managed by the GuardDuty administrator.\n- Route findings to alerting/IR workflows\n- Enforce **least privilege** on access to findings and configs\n- Combine with **defense-in-depth**: hardened RBAC and runtime monitoring'
    },
    'guardduty_eks_runtime_monitoring_enabled': {
        "title": 'GuardDuty detector has EKS Runtime Monitoring enabled',
        "severity": 'Medium',
        "description": 'GuardDuty detectors are evaluated for **EKS Runtime Monitoring** being enabled for Amazon EKS. The configuration is at the detector level and relates to visibility into *process, file, and network* activity on EKS nodes and containers.',
        "service": 'guardduty',
        "recommendation": '- Enable **EKS Runtime Monitoring** with automated agent management across all accounts and clusters\n- Enforce **least privilege** for agents and segment cluster access\n- Integrate findings with response workflows and periodically verify runtime coverage'
    },
    'guardduty_is_enabled': {
        "title": 'GuardDuty detector is enabled and not suspended',
        "severity": 'High',
        "description": "**Amazon GuardDuty** detector existence and health are evaluated per Region. It identifies where GuardDuty isn't enabled for the account, where a detector has no status, or where a detector is configured but `suspended`.",
        "service": 'guardduty',
        "recommendation": 'Enable and keep **GuardDuty** active in all supported Regions and accounts under a delegated admin. Turn on relevant protection plans and auto-enroll new accounts. Avoid `suspended` detectors, enforce **least privilege** for admins, and integrate findings into response for **defense in depth**.'
    },
    'guardduty_lambda_protection_enabled': {
        "title": 'GuardDuty detector has Lambda Protection enabled',
        "severity": 'High',
        "description": '**Amazon GuardDuty detectors** with **Lambda Protection** enabled analyze **Lambda invocation network activity logs** across your account.\n\nEvaluation determines whether the detector has `Lambda Protection` turned on.',
        "service": 'guardduty',
        "recommendation": 'Enable **Lambda Protection** on all detectors in every active Region and account.\n\nApply **least privilege** to Lambda roles, restrict egress with network controls, and integrate findings with alerting and response for **defense in depth**. *In multi-account setups*, manage centrally for consistent coverage.'
    },
    'guardduty_no_high_severity_findings': {
        "title": 'GuardDuty detector has no high severity findings',
        "severity": 'High',
        "description": '**GuardDuty detectors** are evaluated for the presence of **High-severity findings**. This surfaces whether any detector currently has findings labeled `High` by GuardDuty.',
        "service": 'guardduty',
        "recommendation": 'Treat **High findings** as incidents.\n\n- Prioritize triage and containment; isolate affected resources, rotate secrets\n- Automate alerting and response with playbooks; integrate into IR\n- Enforce **least privilege**, network segmentation, and hardened baselines\n- Continuously tune detections and remove unused access to prevent recurrence'
    },
    'guardduty_rds_protection_enabled': {
        "title": 'GuardDuty detector has RDS Protection enabled',
        "severity": 'High',
        "description": 'Active **Amazon GuardDuty detectors** are assessed for **RDS Protection** being enabled, allowing analysis of RDS and Aurora login activity to profile and flag anomalous access patterns.',
        "service": 'guardduty',
        "recommendation": 'Enable **GuardDuty RDS Protection** across all accounts and Regions.\n- Enforce **least privilege** for DB users and rotate credentials\n- Restrict network exposure to databases\n- Integrate findings with alerting and incident response for rapid containment'
    },
    'guardduty_s3_protection_enabled': {
        "title": 'GuardDuty detector has S3 Protection enabled',
        "severity": 'High',
        "description": 'Amazon GuardDuty detectors are evaluated for **S3 Protection**, which analyzes CloudTrail S3 data events to monitor **object-level API activity** (`GetObject`, `PutObject`, `DeleteObject`) across S3 buckets in the account and Region.',
        "service": 'guardduty',
        "recommendation": 'Enable **S3 Protection** across all accounts and Regions to add **defense in depth** for S3. Apply **least privilege** to IAM and bucket policies, keep **Block Public Access** enforced, integrate findings with alerting, and regularly review anomalies to prevent data loss and tampering.'
    },
    'iam_administrator_access_with_mfa': {
        "title": 'Ensure users of groups with AdministratorAccess policy have MFA tokens enabled',
        "severity": 'High',
        "description": 'Ensure users of groups with AdministratorAccess policy have MFA tokens enabled',
        "service": 'iam',
        "recommendation": 'Ensure this repository and its contents should be publicly accessible.'
    },
    'iam_avoid_root_usage': {
        "title": 'Avoid the use of the root accounts',
        "severity": 'High',
        "description": 'Avoid the use of the root account',
        "service": 'iam',
        "recommendation": 'Follow the remediation instructions of the Ensure IAM policies are attached only to groups or roles recommendation.'
    },
    'iam_aws_attached_policy_no_administrative_privileges': {
        "title": 'Ensure IAM AWS-Managed policies that allow full "*:*" administrative privileges are not attached',
        "severity": 'High',
        "description": 'Ensure IAM AWS-Managed policies that allow full "*:*" administrative privileges are not attached',
        "service": 'iam',
        "recommendation": 'It is more secure to start with a minimum set of permissions and grant additional permissions as necessary, rather than starting with permissions that are too lenient and then trying to tighten them later. List policies an analyze if permissions are the least possible to conduct business activities.'
    },
    'iam_check_saml_providers_sts': {
        "title": 'Check if there are SAML Providers then STS can be used',
        "severity": 'Low',
        "description": 'Check if there are SAML Providers then STS can be used',
        "service": 'iam',
        "recommendation": 'Enable SAML provider and use temporary credentials. You can use temporary security credentials to make programmatic requests for AWS resources using the AWS CLI or AWS API (using the AWS SDKs ). The temporary credentials provide the same permissions that you have with use long-term security credentials such as IAM user credentials. In case of not having SAML provider capabilities prevent usage of long-lived credentials.'
    },
    'iam_customer_attached_policy_no_administrative_privileges': {
        "title": 'Ensure IAM Customer-Managed policies that allow full "*:*" administrative privileges are not attached',
        "severity": 'High',
        "description": 'Ensure IAM Customer-Managed policies that allow full "*:*" administrative privileges are not attached',
        "service": 'iam',
        "recommendation": 'It is more secure to start with a minimum set of permissions and grant additional permissions as necessary, rather than starting with permissions that are too lenient and then trying to tighten them later. List policies an analyze if permissions are the least possible to conduct business activities.'
    },
    'iam_customer_unattached_policy_no_administrative_privileges': {
        "title": 'Ensure IAM policies that allow full "*:*" administrative privileges are not created',
        "severity": 'Low',
        "description": 'Ensure IAM policies that allow full "*:*" administrative privileges are not created, may be eventual consistent if an ephemeral resource is using it',
        "service": 'iam',
        "recommendation": 'It is more secure to start with a minimum set of permissions and grant additional permissions as necessary, rather than starting with permissions that are too lenient and then trying to tighten them later. List policies an analyze if permissions are the least possible to conduct business activities.'
    },
    'iam_group_administrator_access_policy': {
        "title": 'Ensure No IAM Groups Have Administrator Access Policy',
        "severity": 'High',
        "description": "This check ensures that no IAM groups in your AWS account have the 'AdministratorAccess' policy attached. IAM users with this policy have unrestricted access to all AWS services and resources, which poses a significant security risk if misused.",
        "service": 'iam',
        "recommendation": "Replace the 'AdministratorAccess' policy with more specific permissions that follow the Principle of Least Privilege. Consider implementing IAM roles such as 'IAM Master' and 'IAM Manager' to manage permissions more securely."
    },
    'iam_inline_policy_allows_privilege_escalation': {
        "title": 'Ensure no IAM Inline policies allow actions that may lead into Privilege Escalation',
        "severity": 'High',
        "description": 'Ensure no Inline IAM policies allow actions that may lead into Privilege Escalation',
        "service": 'iam',
        "recommendation": 'Grant usage permission on a per-resource basis and applying least privilege principle.'
    },
    'iam_inline_policy_no_administrative_privileges': {
        "title": 'Ensure IAM inline policies that allow full "*:*" administrative privileges are not associated to IAM identities',
        "severity": 'High',
        "description": 'Ensure inline policies that allow full "*:*" administrative privileges are not associated to IAM identities',
        "service": 'iam',
        "recommendation": 'It is more secure to start with a minimum set of permissions and grant additional permissions as necessary, rather than starting with permissions that are too lenient and then trying to tighten them later. List policies an analyze if permissions are the least possible to conduct business activities.'
    },
    'iam_inline_policy_no_full_access_to_cloudtrail': {
        "title": 'Ensure IAM inline policies that allow full "cloudtrail:*" privileges are not created',
        "severity": 'Medium',
        "description": 'Ensure IAM inline policies that allow full "cloudtrail:*" privileges are not created',
        "service": 'iam',
        "recommendation": 'It is more secure to start with a minimum set of permissions and grant additional permissions as necessary, rather than starting with permissions that are too lenient and then trying to tighten them later. List policies an analyze if permissions are the least possible to conduct business activities.'
    },
    'iam_inline_policy_no_full_access_to_kms': {
        "title": 'Ensure IAM inline policies that allow full "kms:*" privileges are not created',
        "severity": 'Medium',
        "description": 'Ensure IAM inline policies that allow full "kms:*" privileges are not created',
        "service": 'iam',
        "recommendation": 'It is more secure to start with a minimum set of permissions and grant additional permissions as necessary, rather than starting with permissions that are too lenient and then trying to tighten them later. List policies an analyze if permissions are the least possible to conduct business activities.'
    },
    'iam_no_custom_policy_permissive_role_assumption': {
        "title": 'Ensure that no custom IAM policies exist which allow permissive role assumption (e.g. sts:AssumeRole on *)',
        "severity": 'High',
        "description": 'Ensure that no custom IAM policies exist which allow permissive role assumption (e.g. sts:AssumeRole on *)',
        "service": 'iam',
        "recommendation": 'Use the least privilege principle when granting permissions.'
    },
    'iam_no_expired_server_certificates_stored': {
        "title": 'Ensure that all the expired SSL/TLS certificates stored in AWS IAM are removed.',
        "severity": 'Critical',
        "description": 'Ensure that all the expired SSL/TLS certificates stored in AWS IAM are removed.',
        "service": 'iam',
        "recommendation": 'Deleting the certificate could have implications for your application if you are using an expired server certificate with Elastic Load Balancing, CloudFront, etc. One has to make configurations at respective services to ensure there is no interruption in application functionality.'
    },
    'iam_no_root_access_key': {
        "title": 'Ensure no root account access key exists',
        "severity": 'Critical',
        "description": 'Ensure no root account access key exists',
        "service": 'iam',
        "recommendation": 'Use the credential report to check the user and ensure the access_key_1_active and access_key_2_active fields are set to FALSE. If using AWS Organizations, consider enabling Centralized Root Management and removing individual root credentials.'
    },
    'iam_password_policy_expires_passwords_within_90_days_or_less': {
        "title": 'Ensure IAM password policy expires passwords within 90 days or less',
        "severity": 'Medium',
        "description": 'Ensure IAM password policy expires passwords within 90 days or less',
        "service": 'iam',
        "recommendation": 'Ensure Password expiration period (in days): is set to 90 or less.'
    },
    'iam_password_policy_lowercase': {
        "title": 'Ensure IAM password policy require at least one lowercase letter',
        "severity": 'Medium',
        "description": 'Ensure IAM password policy requires at least one uppercase letter',
        "service": 'iam',
        "recommendation": 'Ensure "Requires at least one lowercase letter" is checked under "Password Policy".'
    },
    'iam_password_policy_minimum_length_14': {
        "title": 'Ensure IAM password policy requires minimum length of 14 or greater',
        "severity": 'Medium',
        "description": 'Ensure IAM password policy requires minimum length of 14 or greater',
        "service": 'iam',
        "recommendation": 'Ensure "Minimum password length" is checked under "Password Policy".'
    },
    'iam_password_policy_number': {
        "title": 'Ensure IAM password policy require at least one number',
        "severity": 'Medium',
        "description": 'Ensure IAM password policy require at least one number',
        "service": 'iam',
        "recommendation": 'Ensure "Require at least one number" is checked under "Password Policy".'
    },
    'iam_password_policy_reuse_24': {
        "title": 'Ensure IAM password policy prevents password reuse: 24 or greater',
        "severity": 'Medium',
        "description": 'Ensure IAM password policy prevents password reuse: 24 or greater',
        "service": 'iam',
        "recommendation": 'Ensure "Number of passwords to remember" is set to 24.'
    },
    'iam_password_policy_symbol': {
        "title": 'Ensure IAM password policy require at least one symbol',
        "severity": 'Medium',
        "description": 'Ensure IAM password policy require at least one symbol',
        "service": 'iam',
        "recommendation": 'Ensure "Require at least one non-alphanumeric character" is checked under "Password Policy".'
    },
    'iam_password_policy_uppercase': {
        "title": 'Ensure IAM password policy requires at least one uppercase letter',
        "severity": 'Medium',
        "description": 'Ensure IAM password policy requires at least one uppercase letter',
        "service": 'iam',
        "recommendation": 'Ensure "Requires at least one uppercase letter" is checked under "Password Policy".'
    },
    'iam_policy_allows_privilege_escalation': {
        "title": 'Ensure no Customer Managed IAM policies allow actions that may lead into Privilege Escalation',
        "severity": 'High',
        "description": 'Ensure no Customer Managed IAM policies allow actions that may lead into Privilege Escalation',
        "service": 'iam',
        "recommendation": 'Grant usage permission on a per-resource basis and applying least privilege principle.'
    },
    'iam_policy_attached_only_to_group_or_roles': {
        "title": 'Ensure IAM policies are attached only to groups or roles',
        "severity": 'Low',
        "description": 'Ensure IAM policies are attached only to groups or roles',
        "service": 'iam',
        "recommendation": 'Remove any policy attached directly to the user. Use groups or roles instead.'
    },
    'iam_policy_cloudshell_admin_not_attached': {
        "title": 'Check if IAM identities (users,groups,roles) have the AWSCloudShellFullAccess policy attached.',
        "severity": 'Medium',
        "description": 'This control checks whether an IAM identity (user, role, or group) has the AWS managed policy AWSCloudShellFullAccess attached. The control fails if an IAM identity has the AWSCloudShellFullAccess policy attached.',
        "service": 'iam',
        "recommendation": 'Detach the AWSCloudShellFullAccess policy from the IAM identity to restrict excessive permissions and adhere to the principle of least privilege.'
    },
    'iam_policy_no_full_access_to_cloudtrail': {
        "title": 'Ensure IAM policies that allow full "cloudtrail:*" privileges are not created',
        "severity": 'Medium',
        "description": 'Ensure IAM policies that allow full "cloudtrail:*" privileges are not created',
        "service": 'iam',
        "recommendation": 'It is more secure to start with a minimum set of permissions and grant additional permissions as necessary, rather than starting with permissions that are too lenient and then trying to tighten them later. List policies an analyze if permissions are the least possible to conduct business activities.'
    },
    'iam_policy_no_full_access_to_kms': {
        "title": 'Ensure IAM policies that allow full "kms:*" privileges are not created',
        "severity": 'Medium',
        "description": 'Ensure IAM policies that allow full "kms:*" privileges are not created',
        "service": 'iam',
        "recommendation": 'It is more secure to start with a minimum set of permissions and grant additional permissions as necessary, rather than starting with permissions that are too lenient and then trying to tighten them later. List policies an analyze if permissions are the least possible to conduct business activities.'
    },
    'iam_role_administratoraccess_policy': {
        "title": 'Ensure IAM Roles do not have AdministratorAccess policy attached',
        "severity": 'High',
        "description": 'Ensure IAM Roles do not have AdministratorAccess policy attached',
        "service": 'iam',
        "recommendation": 'Apply the principle of least privilege. Instead of AdministratorAccess, assign only the permissions necessary for specific roles and tasks. Create custom IAM policies with minimal permissions based on the principle of least privilege.'
    },
    'iam_role_cross_account_readonlyaccess_policy': {
        "title": 'Ensure IAM Roles do not have ReadOnlyAccess access for external AWS accounts',
        "severity": 'High',
        "description": 'Ensure IAM Roles do not have ReadOnlyAccess access for external AWS accounts',
        "service": 'iam',
        "recommendation": 'Remove the AWS-managed ReadOnlyAccess policy from all roles that have a trust policy, including third-party cloud accounts, or remove third-party cloud accounts from the trust policy of all roles that need the ReadOnlyAccess policy.'
    },
    'iam_role_cross_service_confused_deputy_prevention': {
        "title": 'Ensure IAM Service Roles prevents against a cross-service confused deputy attack',
        "severity": 'High',
        "description": 'Ensure IAM Service Roles prevents against a cross-service confused deputy attack',
        "service": 'iam',
        "recommendation": "To mitigate cross-service confused deputy attacks, it's recommended to use the aws:SourceArn and aws:SourceAccount global condition context keys in your IAM role trust policies. If the role doesn't support these fields, consider implementing alternative security measures, such as defining more restrictive resource-based policies or using service-specific trust policies, to limit the role's permissions and exposure. For detailed guidance, refer to AWS's documentation on preventing cross-service confused deputy issues."
    },
    'iam_root_credentials_management_enabled': {
        "title": 'Ensure centralized root credentials management is enabled',
        "severity": 'High',
        "description": 'Checks if centralized management of root credentials for member accounts in AWS Organizations is enabled. This ensures that root credentials are managed centrally, reducing the risk of unauthorized access or mismanagement.',
        "service": 'iam',
        "recommendation": 'Enable centralized management of root access for member accounts using the CLI or IAM console.'
    },
    'iam_root_hardware_mfa_enabled': {
        "title": 'Ensure only hardware MFA is enabled for the root account',
        "severity": 'Critical',
        "description": 'Ensure only hardware MFA is enabled for the root account',
        "service": 'iam',
        "recommendation": 'Using IAM console navigate to Dashboard and expand Activate MFA on your root account. If using AWS Organizations, consider enabling Centralized Root Management and removing individual root credentials.'
    },
    'iam_root_mfa_enabled': {
        "title": 'Ensure MFA is enabled for the root account',
        "severity": 'Critical',
        "description": 'Ensure MFA is enabled for the root account',
        "service": 'iam',
        "recommendation": 'Using IAM console navigate to Dashboard and expand Activate MFA on your root account. If using AWS Organizations, consider enabling Centralized Root Management and removing individual root credentials.'
    },
    'iam_rotate_access_key_90_days': {
        "title": 'Ensure access keys are rotated every 90 days or less',
        "severity": 'Medium',
        "description": 'Ensure access keys are rotated every 90 days or less',
        "service": 'iam',
        "recommendation": 'Use the credential report to  ensure  access_key_X_last_rotated  is less than 90 days ago.'
    },
    'iam_securityaudit_role_created': {
        "title": 'Ensure a Security Audit role has been created to conduct security audits',
        "severity": 'Low',
        "description": 'Ensure a Security Audit role has been created to conduct security audits',
        "service": 'iam',
        "recommendation": 'Create an IAM role for conduct security audits with AWS.'
    },
    'iam_support_role_created': {
        "title": 'Ensure a support role has been created to manage incidents with AWS Support',
        "severity": 'Medium',
        "description": 'Ensure a support role has been created to manage incidents with AWS Support',
        "service": 'iam',
        "recommendation": 'Create an IAM role for managing incidents with AWS.'
    },
    'iam_user_accesskey_unused': {
        "title": 'Ensure unused User Access Keys are disabled',
        "severity": 'Medium',
        "description": 'Ensure unused User Access Keys are disabled',
        "service": 'iam',
        "recommendation": 'Find the credentials that they were using and ensure that they are no longer operational. Ideally, you delete credentials if they are no longer needed. You can always recreate them at a later date if the need arises. At the very least, you should change the password or deactivate the access keys so that the former users no longer have access.'
    },
    'iam_user_administrator_access_policy': {
        "title": 'Ensure No IAM Users Have Administrator Access Policy',
        "severity": 'High',
        "description": "This check ensures that no IAM users in your AWS account have the 'AdministratorAccess' policy attached. IAM users with this policy have unrestricted access to all AWS services and resources, which poses a significant security risk if misused.",
        "service": 'iam',
        "recommendation": "Replace the 'AdministratorAccess' policy with more specific permissions that follow the Principle of Least Privilege. Consider implementing IAM roles such as 'IAM Master' and 'IAM Manager' to manage permissions more securely."
    },
    'iam_user_console_access_unused': {
        "title": 'Ensure unused user console access are disabled',
        "severity": 'Medium',
        "description": 'Ensure unused user console access are disabled',
        "service": 'iam',
        "recommendation": 'Find the credentials that they were using and ensure that they are no longer operational. Ideally, you delete credentials if they are no longer needed. You can always recreate them at a later date if the need arises. At the very least, you should change the password or deactivate the access keys so that the former users no longer have access.'
    },
    'iam_user_hardware_mfa_enabled': {
        "title": 'Check if IAM users have Hardware MFA enabled.',
        "severity": 'Medium',
        "description": 'Check if IAM users have Hardware MFA enabled.',
        "service": 'iam',
        "recommendation": 'Enable hardware MFA device for an IAM user from the AWS Management Console, the command line, or the IAM API.'
    },
    'iam_user_mfa_enabled_console_access': {
        "title": 'Ensure multi-factor authentication (MFA) is enabled for all IAM users that have a console password.',
        "severity": 'High',
        "description": 'Ensure multi-factor authentication (MFA) is enabled for all IAM users that have a console password.',
        "service": 'iam',
        "recommendation": "Enable MFA for the user's account. MFA is a simple best practice that adds an extra layer of protection on top of your user name and password. Recommended to use hardware keys over virtual MFA."
    },
    'iam_user_no_setup_initial_access_key': {
        "title": 'Do not setup access keys during initial user setup for all IAM users that have a console password',
        "severity": 'Medium',
        "description": 'Do not setup access keys during initial user setup for all IAM users that have a console password',
        "service": 'iam',
        "recommendation": 'From the IAM console: generate credential report and disable not required keys.'
    },
    'iam_user_two_active_access_key': {
        "title": 'Check if IAM users have two active access keys',
        "severity": 'Medium',
        "description": 'Check if IAM users have two active access keys',
        "service": 'iam',
        "recommendation": 'Avoid using long lived access keys.'
    },
    'iam_user_with_temporary_credentials': {
        "title": 'Ensure users make use of temporary credentials assuming IAM roles',
        "severity": 'Medium',
        "description": 'Ensure users make use of temporary credentials assuming IAM roles',
        "service": 'iam',
        "recommendation": "As a best practice, use temporary security credentials (IAM roles) instead of creating long-term credentials like access keys, and don't create AWS account root user access keys."
    },
    'inspector2_active_findings_exist': {
        "title": 'Inspector2 is enabled with no active findings',
        "severity": 'High',
        "description": '**Amazon Inspector2** active findings are assessed across eligible resources when the service is `ENABLED`.\n\nIndicates whether any findings remain in the **Active** state versus none.',
        "service": 'inspector2',
        "recommendation": 'Prioritize and remediate **Active findings** quickly: patch hosts and runtimes, update/rebuild images, fix vulnerable code, and close unintended exposure.\n\nApply **least privilege**, use **defense in depth**, and avoid broad suppressions. Integrate findings into CI/CD and vulnerability management for continuous prevention.'
    },
    'inspector2_is_enabled': {
        "title": 'Inspector2 is enabled for Amazon EC2 instances, ECR container images, Lambda functions, and Lambda code',
        "severity": 'Medium',
        "description": '**Amazon Inspector 2** activation and coverage across regions, verifying that scanning is active for **EC2**, **ECR**, **Lambda functions**, and **Lambda code** where applicable.\n\nIt flags missing account activation or gaps in any scan type.',
        "service": 'inspector2',
        "recommendation": 'Enable **Amazon Inspector 2** across all regions and activate scans for **EC2**, **ECR**, **Lambda**, and **Lambda code**.\n\nApply **defense in depth**: auto-enable coverage for new workloads, integrate findings with patching and CI/CD gates, enforce remediation SLAs, and grant only **least privilege** to process and act on findings.'
    },
    'kafka_cluster_encryption_at_rest_uses_cmk': {
        "title": 'Kafka cluster has encryption at rest enabled with a customer managed key (CMK) or is serverless',
        "severity": 'Medium',
        "description": 'Amazon MSK clusters are inspected for **encryption at rest** using a **customer-managed KMS key** for data volumes. Serverless clusters are inherently encrypted. Provisioned clusters are recognized only when the configured `DataVolumeKMSKeyId` corresponds to a customer-managed key.',
        "service": 'kafka',
        "recommendation": 'Use a **customer-managed KMS key** for MSK at-rest encryption. Apply **least privilege** in key policies and grants, enable **key rotation**, and log key use for auditing. Enforce **separation of duties** between MSK admins and KMS key custodians, and regularly review access, aliases, and pending-deletion states.'
    },
    'kafka_cluster_enhanced_monitoring_enabled': {
        "title": 'Amazon MSK cluster has enhanced monitoring enabled',
        "severity": 'Medium',
        "description": '**Amazon MSK clusters** are assessed for **enhanced monitoring** levels beyond `DEFAULT` (e.g., `PER_BROKER`, `PER_TOPIC_PER_BROKER`, `PER_TOPIC_PER_PARTITION`).\n\n*Serverless clusters* include enhanced monitoring by design; provisioned clusters are evaluated by their configured monitoring level.',
        "service": 'kafka',
        "recommendation": 'Select an enhanced level (e.g., `PER_BROKER` or finer) and establish **observability**: prioritize telemetry for broker resources, replication health, and consumer lag. Configure alerts and dashboards aligned to SLOs to enable proactive scaling and rapid incident containment. *Balance granularity with cost*.'
    },
    'kafka_cluster_in_transit_encryption_enabled': {
        "title": 'Kafka cluster has encryption in transit enabled',
        "severity": 'High',
        "description": "**Amazon MSK clusters** are evaluated for **encryption in transit** on both paths: **clientbroker** set to `TLS` only and **inter-broker** encryption enabled. *Serverless clusters provide this by default*.\n\nThe finding highlights clusters where client-broker traffic isn't `TLS`-only or inter-broker encryption is turned off.",
        "service": 'kafka',
        "recommendation": 'Enforce end-to-end transport protection:\n- Require `client_broker=TLS` for all clients\n- Enable `in_cluster=true` for broker-to-broker links\n\nApply **defense in depth**: restrict network paths, prefer private connectivity, and use strong client authentication with **least privilege** authorization to limit blast radius.'
    },
    'kafka_cluster_is_public': {
        "title": 'Kafka cluster is not publicly accessible',
        "severity": 'Critical',
        "description": '**Amazon MSK clusters** with broker endpoints **exposed to the public Internet**.\n\nServerless clusters are private by default; provisioned clusters are evaluated for their `public access` configuration.',
        "service": 'kafka',
        "recommendation": 'Keep brokers private within the VPC by disabling public access and limiting exposure to trusted networks.\n\nEnforce strong auth (SASL/IAM, SASL/SCRAM, or mTLS), require TLS, and apply Kafka ACLs. Provide access via VPN, bastion, or private networking (peering/Transit Gateway). Apply **least privilege** and monitor broker connections.'
    },
    'kafka_cluster_mutual_tls_authentication_enabled': {
        "title": 'Kafka cluster has TLS authentication enabled',
        "severity": 'High',
        "description": 'Amazon MSK clusters enforce **client authentication** on client-to-broker connections. Serverless clusters use TLS-based authentication by default; provisioned clusters must have **mutual TLS (mTLS)** explicitly enabled.',
        "service": 'kafka',
        "recommendation": 'Enable **mutual TLS** for client-broker traffic and disable `PLAINTEXT` listeners. Issue short-lived client certificates from a managed CA with rotation. Apply **least privilege** using Kafka ACLs, restrict network access to trusted sources, and monitor authentication events as part of **defense in depth**.'
    },
    'kafka_cluster_unrestricted_access_disabled': {
        "title": 'Kafka cluster requires authentication',
        "severity": 'Critical',
        "description": 'Amazon MSK clusters are evaluated for **unauthenticated client access**. Serverless clusters inherently require authentication; provisioned clusters are checked for configurations that allow **unrestricted connections** rather than authenticated clients.',
        "service": 'kafka',
        "recommendation": 'Disable **unauthenticated access** and require **strong client authentication** (mTLS or IAM/SASL).\n- Enforce **least privilege** with scoped ACLs\n- Restrict network paths via private connectivity and tight security groups\n- Encrypt in transit, monitor access, and rotate credentials regularly'
    },
    'kafka_cluster_uses_latest_version': {
        "title": 'MSK cluster uses the latest Kafka version or is serverless with AWS-managed version',
        "severity": 'Medium',
        "description": '**Amazon MSK clusters** are evaluated for use of the latest supported **Apache Kafka version**. Provisioned clusters are compared to the most recent release, while **serverless clusters** are treated as automatically managed for versioning.',
        "service": 'kafka',
        "recommendation": 'Adopt a controlled upgrade strategy:\n- Track MSK version support and upgrade before end of support\n- Test in staging and schedule maintenance windows\n- Use blue/green or rolling upgrades to reduce downtime\n- Validate client compatibility and security settings\n- Consider serverless MSK if automatic versioning fits your risk model'
    },
    'kafka_connector_in_transit_encryption_enabled': {
        "title": 'MSK Connect connector has encryption in transit enabled',
        "severity": 'High',
        "description": '**MSK Connect connectors** are evaluated for **in-transit encryption** using `TLS` on client connections to Kafka brokers and connected systems.',
        "service": 'kafka',
        "recommendation": 'Require **TLS** for all connector communications and disallow plaintext. Prefer private connectivity, validate certificates, and use modern cipher suites. Pair with **mutual authentication** and **least privilege** roles for defense-in-depth. Regularly review connector configs to avoid non-TLS endpoints.'
    },
    'kinesis_stream_data_retention_period': {
        "title": 'Kinesis stream retains data for at least the required minimum hours',
        "severity": 'Medium',
        "description": '**Kinesis Data Streams** retention window is evaluated to confirm records are kept for at least the configured minimum duration (default `168` hours).',
        "service": 'kinesis',
        "recommendation": 'Set the **retention period** to exceed worst-case consumer lag, replay needs, and compliance windows; use at least `168` hours by default (or customize as necessary) and raise as required. Enforce **change control** and least privilege on retention changes, monitor consumer lag, and maintain **secondary durability** (e.g., archival) for critical streams.'
    },
    'kinesis_stream_encrypted_at_rest': {
        "title": 'Kinesis stream is encrypted at rest with KMS',
        "severity": 'High',
        "description": '**Amazon Kinesis Data Streams** with **server-side encryption** use **AWS KMS** to protect records at rest. The evaluation determines whether a stream has `SSE-KMS` configured with a KMS key; streams lacking KMS-based at rest encryption are identified.',
        "service": 'kinesis',
        "recommendation": 'Enable **SSE-KMS** on all streams.\n- Use **customer-managed keys** for rotation and ownership\n- Enforce **least privilege** on KMS grants; limit cross-account use\n- Monitor key usage and require encryption in CI/CD'
    },
    'kms_cmk_are_used': {
        "title": 'KMS customer managed key is enabled or scheduled for deletion',
        "severity": 'Low',
        "description": '**Customer-managed KMS keys** are assessed by key state. Keys in `Enabled` are considered in use. Keys not `Enabled` and not `PendingDeletion` are identified as unused, while those in `PendingDeletion` are recognized as scheduled for removal.',
        "service": 'kms',
        "recommendation": 'Adopt a **key lifecycle**: confirm actual usage with logs, owners, and tags; keep keys `Enabled` only when required; otherwise **schedule deletion** with a waiting period.\n\nEnforce **least privilege** to enable/disable or delete keys, require approvals, and monitor KMS activity with **separation of duties**.'
    },
    'kms_cmk_not_deleted_unintentionally': {
        "title": 'AWS KMS customer managed key is not scheduled for deletion',
        "severity": 'Critical',
        "description": '**Customer-managed KMS keys** are evaluated for the `PendingDeletion` state, indicating a scheduled deletion during the mandatory waiting period.',
        "service": 'kms',
        "recommendation": 'Prevent unintended deletion:\n- Enforce **least privilege** and **separation of duties** for key admins\n- Require change approvals and alerts on deletion events\n- Prefer **disabling** unused keys over deleting\n- Set sufficient waiting periods and review keys in `PendingDeletion` to verify authorization'
    },
    'kms_cmk_not_multi_region': {
        "title": 'AWS KMS customer managed key is single-Region',
        "severity": 'Medium',
        "description": '**AWS KMS customer-managed keys** in an `Enabled` state are assessed for the `multi-Region` setting. The finding highlights keys with the `multi-Region` property enabled.',
        "service": 'kms',
        "recommendation": 'Prefer **single-Region keys** by default; use **multi-Region** only with a documented need. Apply **least privilege** and **separation of duties**; limit who can create or replicate such keys. Isolate per Region/tenant/workload, standardize policy and logging across Regions, and retire multi-Region keys where unnecessary.'
    },
    'kms_cmk_rotation_enabled': {
        "title": 'KMS customer-managed symmetric CMK has automatic rotation enabled',
        "severity": 'High',
        "description": '**Customer-managed KMS symmetric keys** in the `Enabled` state are evaluated to confirm `automatic rotation` of key material is configured',
        "service": 'kms',
        "recommendation": 'Enable **automatic rotation** on customer-managed symmetric KMS keys and choose a rotation period that meets policy. Enforce **least privilege** and **separation of duties** for key administration versus usage. Monitor key lifecycle events and use on-demand rotation when compromise is suspected.'
    },
    'kms_key_not_publicly_accessible': {
        "title": 'Cloud KMS key does not grant access to allUsers or allAuthenticatedUsers',
        "severity": 'Critical',
        "description": '**KMS keys** are assessed for **excessive access** in key policies or grants, including `*` principals and broadly scoped permissions to multiple identities.',
        "service": 'kms',
        "recommendation": 'Apply **least privilege** to KMS keys:\n- Restrict principals to specific roles and accounts\n- Prefer narrow, time-bound grants\n- Separate key administration from usage\n- Use conditions to limit context\n- Review regularly and remove wildcard or cross-account exposure'
    },
    'lightsail_database_public': {
        "title": 'Lightsail database public access disabled',
        "severity": 'High',
        "description": '**Lightsail managed database** is evaluated for **public accessibility**. When `public mode` is enabled, the database accepts connections from the Internet using its endpoint and port; otherwise, access is limited to authorized Lightsail resources.',
        "service": 'lightsail',
        "recommendation": 'Disable **public mode** and keep the database reachable only from trusted, private networks.\n\n- Enforce **least privilege** and network segmentation\n- Use bastion hosts, tunnels, or private endpoints for admin access\n- If exposure is unavoidable, restrict by IP, rotate credentials, and monitor connections for **defense in depth**'
    },
    'lightsail_instance_automated_snapshots': {
        "title": 'Lightsail instance has automated snapshots enabled',
        "severity": 'Medium',
        "description": '**Amazon Lightsail instances** with **automatic daily snapshots** enabled are identified. The evaluation checks if an instance is configured to take recurring snapshots at a scheduled time.',
        "service": 'lightsail',
        "recommendation": 'Enable **automatic snapshots** on Lightsail instances and align the schedule with low-traffic windows. Apply **least privilege** to snapshot create/delete, and regularly test restores. Use **defense in depth**: retain multiple versions and replicate backups *for critical workloads* across regions or accounts.'
    },
    'lightsail_instance_public': {
        "title": 'Lightsail instance has no publicly accessible ports',
        "severity": 'High',
        "description": '**Lightsail instances** that have a **public IP** and at least one firewall rule allowing **public ports** are treated as publicly exposed. The evaluation inspects instance addressing and port rules to detect any port or range marked `public`.',
        "service": 'lightsail',
        "recommendation": 'Apply **least privilege** network access: close unused ports, restrict sources (avoid `0.0.0.0/0`), and review IPv4/IPv6 rules. Use a **VPN** or **bastion host** for administration. Place services behind private networking or load balancers, and harden/monitor any required public endpoints.'
    },
    'lightsail_static_ip_unused': {
        "title": 'Lightsail static IP is associated with an instance',
        "severity": 'Low',
        "description": '**Amazon Lightsail static IPs** detected as **not associated** with any instance, indicating reserved but unused addresses.\n\nThe evaluation focuses on the association state of each static IP to highlight potential leftovers.',
        "service": 'lightsail',
        "recommendation": 'Release unused static IPs or attach them to the intended instance.\n\nApply **least privilege** for IP allocation, enforce tagging and ownership, and run periodic audits with alerts for unattached addresses. *If reservation is required*, document purpose and set a time limit to prevent drift and cost.'
    },
    'macie_automated_sensitive_data_discovery_enabled': {
        "title": 'Macie automated sensitive data discovery is enabled',
        "severity": 'High',
        "description": "**Amazon Macie** administrator account has **automated sensitive data discovery** enabled for S3 data. The evaluation confirms the feature's status for the account in each Region.",
        "service": 'macie',
        "recommendation": 'Enable and maintain `automated sensitive data discovery` for the Macie administrator across required Regions. Include relevant buckets, tune identifiers and allow lists to reduce noise, and route findings to monitoring. Complement with **least privilege** on S3 and **defense in depth** for data protection.'
    },
    'macie_is_enabled': {
        "title": 'Amazon Macie is enabled',
        "severity": 'Medium',
        "description": '**Amazon Macie** status is assessed per region with **S3** presence to determine if sensitive data discovery is operational. The outcome reflects whether Macie is active or in a `PAUSED`/not enabled state for the account and region.',
        "service": 'macie',
        "recommendation": 'Enable and maintain **Amazon Macie** in all regions hosting **S3** data. Use continuous sensitive data discovery, apply custom classifications for your data types, and route findings to monitoring. Enforce least privilege for Macie access and strengthen defense in depth with restrictive bucket policies and access controls.'
    },
    'memorydb_cluster_auto_minor_version_upgrades': {
        "title": 'MemoryDB cluster has automatic minor version upgrades enabled',
        "severity": 'Medium',
        "description": '**MemoryDB clusters** are evaluated for the `auto_minor_version_upgrade` setting that automatically applies new minor engine versions.',
        "service": 'memorydb',
        "recommendation": 'Enable **automatic minor version upgrades** (`auto_minor_version_upgrade=true`) for all clusters. Schedule updates in a maintenance window, validate in staging, and keep rollback plans. Apply **defense in depth** with strict ACLs and monitoring to limit exposure between releases.'
    },
    'mq_broker_active_deployment_mode': {
        "title": 'Apache ActiveMQ broker is configured in active/standby Multi-AZ deployment mode',
        "severity": 'Low',
        "description": '**ActiveMQ broker deployment mode** is configured as **active/standby** (`ACTIVE_STANDBY_MULTI_AZ`), indicating a redundant pair operating across Availability Zones',
        "service": 'mq',
        "recommendation": 'Adopt **active/standby deployment** for ActiveMQ brokers to provide multi-AZ resilience.\n\nDesign clients for **failover** with retries and idempotent processing, validate recovery through regular **failover testing**, monitor broker health, and apply **least privilege** to limit blast radius.'
    },
    'mq_broker_auto_minor_version_upgrades': {
        "title": 'Amazon MQ broker has automated minor version upgrades enabled',
        "severity": 'Low',
        "description": '**Amazon MQ brokers** have `autoMinorVersionUpgrade` enabled to automatically apply supported minor and patch engine updates during the scheduled maintenance window.',
        "service": 'mq',
        "recommendation": 'Enable `autoMinorVersionUpgrade` on all brokers to reduce patch latency.\n\n- Align upgrades with a defined maintenance window\n- Validate changes in staging before production\n- Monitor broker health and logs after updates\n- Maintain HA and tested backups for rollback (*defense in depth*)'
    },
    'mq_broker_cluster_deployment_mode': {
        "title": 'MQ RabbitMQ broker has cluster (multi-AZ) deployment mode',
        "severity": 'Medium',
        "description": '**Amazon MQ RabbitMQ brokers** are assessed for **cluster deployment mode** (`CLUSTER_MULTI_AZ`) with nodes spread across multiple AZs and shared state.\n\nBrokers configured otherwise are identified.',
        "service": 'mq',
        "recommendation": 'Use **cluster deployment** (`CLUSTER_MULTI_AZ`) for RabbitMQ to remove single-instance risk.\n\nApply **resiliency by design**: clients auto-reconnect, retries with backoff, and idempotent processing; test failover, size for node loss, and enforce **least privilege** with monitoring for defense in depth.'
    },
    'mq_broker_logging_enabled': {
        "title": 'MQ broker has general logging enabled and, for ActiveMQ, audit logging enabled',
        "severity": 'Low',
        "description": '**Amazon MQ brokers** have logging to **CloudWatch Logs** enabled per engine type: **ActiveMQ** requires both `general` and `audit` logs; **RabbitMQ** requires `general` logs.',
        "service": 'mq',
        "recommendation": 'Enable centralized **CloudWatch Logs** for brokers. For **ActiveMQ**, turn on both `general` and `audit` logs; for **RabbitMQ**, enable `general` logs.\n\nApply **least privilege** to log access, set retention, and create alerts for anomalous events to strengthen **defense in depth**.'
    },
    'mq_broker_not_publicly_accessible': {
        "title": 'Amazon MQ broker is not publicly accessible',
        "severity": 'High',
        "description": '**Amazon MQ brokers** are evaluated for **public accessibility**, determining whether a broker exposes a public endpoint or is restricted to VPC-only connectivity via its `publicly accessible` setting.',
        "service": 'mq',
        "recommendation": 'Prefer private deployment: set `publicly_accessible=false`, place brokers in private subnets, and restrict security groups to trusted producers/consumers. Use private connectivity (VPC endpoints, peering, VPN/Direct Connect). Enforce strong authn and authorization maps, and allow only required protocol ports. Apply **least privilege**.'
    },
    'neptune_cluster_backup_enabled': {
        "title": 'Neptune cluster has automated backups enabled with retention period equal to or greater than the configured minimum',
        "severity": 'Medium',
        "description": 'Neptune DB cluster automated backup is enabled and retention days are more than the required minimum retention period (default to `7` days).',
        "service": 'neptune',
        "recommendation": 'Ensure automated backups are enabled and retention aligns with your **RPO/RTO** and regulatory requirements (at least `7` days).\n\n- Define backup lifecycle and storage retention policies\n- Regularly test restore procedures and monitor backup health\n- Incorporate backups into Disaster Recovery and retention governance'
    },
    'neptune_cluster_copy_tags_to_snapshots': {
        "title": 'Neptune DB cluster is configured to copy tags to snapshots.',
        "severity": 'Low',
        "description": 'Neptune DB cluster is configured to copy all tags to snapshots when snapshots are created.',
        "service": 'neptune',
        "recommendation": 'Preserve metadata by enabling tag inheritance for snapshots and enforcing a consistent tagging strategy.\n\n- Adopt a standardized tag taxonomy\n- Use tag-based access controls and apply least privilege\n- Automate tagging and policy checks in provisioning to prevent untagged snapshots'
    },
    'neptune_cluster_deletion_protection': {
        "title": 'Neptune cluster has deletion protection enabled',
        "severity": 'Medium',
        "description": 'Neptune DB cluster has **deletion protection** enabled.',
        "service": 'neptune',
        "recommendation": 'Enable **deletion protection** for production Neptune clusters and apply the principles of **least privilege** and **separation of duties** for delete operations.\n\nEnforce change-control approvals, restrict delete permissions to audited roles, and limit automated workflows that can perform destructive actions to prevent accidental or malicious deletions.'
    },
    'neptune_cluster_iam_authentication_enabled': {
        "title": 'Neptune cluster has IAM authentication enabled',
        "severity": 'Medium',
        "description": 'Neptune DB clusters are evaluated for **IAM database authentication**. \n\nIf this setting is enabled, the cluster supports IAM-based authentication.\nIf disabled, the cluster requires traditional database credentials instead.',
        "service": 'neptune',
        "recommendation": 'Adopt **IAM database authentication** and centralized identity management to remove static DB credentials and improve auditability.\n\n- Enforce **least privilege** for database roles\n- Use short-lived credentials, centralized rotation and logging\n- Apply defense-in-depth and integrate DB access with IAM for accountability'
    },
    'neptune_cluster_integration_cloudwatch_logs': {
        "title": 'Neptune cluster has CloudWatch audit logs enabled',
        "severity": 'Medium',
        "description": 'Neptune DB cluster is inspected for CloudWatch export of **audit** events. The finding indicates whether the cluster publishes `audit` logs to CloudWatch; a failed status in the report means the `audit` export is not enabled and audit records are not being forwarded to CloudWatch for centralized logging and review.',
        "service": 'neptune',
        "recommendation": 'Enable and centralize **audit logging** for Neptune by exporting `audit` events to CloudWatch Logs and integrating with monitoring or SIEM.\n\n- Enforce **least privilege** on log access\n- Configure retention, encryption, and alerting for anomalous queries\n\nThis supports proactive detection and forensic readiness.'
    },
    'neptune_cluster_multi_az': {
        "title": 'Neptune cluster has Multi-AZ enabled',
        "severity": 'Medium',
        "description": 'Amazon Neptune DB clusters are evaluated for `Multi-AZ` deployment by checking whether the cluster has read-replica instances distributed across multiple Availability Zones.\n\nA failing result indicates the cluster is deployed in a single AZ and lacks read-replicas that enable automatic promotion and cross-AZ failover.',
        "service": 'neptune',
        "recommendation": 'Adopt a **high availability** deployment model for production Neptune clusters by placing read-replicas in separate Availability Zones to avoid single points of failure.\n\nRegularly test automated failover and combine HA with robust backup and recovery practices as part of a defense-in-depth strategy.'
    },
    'neptune_cluster_public_snapshot': {
        "title": 'NeptuneDB cluster snapshot is not publicly shared',
        "severity": 'Critical',
        "description": 'Neptune DB manual cluster snapshot is evaluated to determine if its restore attributes allow access to all AWS accounts *(public)*.\n\nA failed status in the report means the snapshot is publicly shared and can be copied or restored by any AWS account; **PASS** means it is not shared publicly.',
        "service": 'neptune',
        "recommendation": 'Avoid public sharing and apply **least privilege** when granting snapshot access: share only with specific AWS accounts or roles.\n\nUse **encryption**, enforce automated policies and regular audits, and apply **separation of duties** and tagging to control and track snapshot access.'
    },
    'neptune_cluster_snapshot_encrypted': {
        "title": 'Neptune DB cluster snapshot is encrypted at rest',
        "severity": 'Medium',
        "description": "Neptune DB cluster snapshot is encrypted at rest. The evaluation looks at whether each snapshot's encrypted attribute is enabled, confirming that the data is protected while stored.",
        "service": 'neptune',
        "recommendation": 'Protect snapshot data by enforcing **encryption at rest** and strong key governance.\n\n- Use **customer-managed keys** with controlled lifecycle and rotation\n- Apply **least privilege** to snapshot access and sharing\n- Prevent creation of unencrypted snapshots via organizational configuration and policy controls'
    },
    'neptune_cluster_storage_encrypted': {
        "title": 'Neptune cluster storage is encrypted at rest',
        "severity": 'High',
        "description": "Neptune DB cluster is evaluated for **encryption at rest**. Indicating the cluster's underlying storage is not encrypted.",
        "service": 'neptune',
        "recommendation": 'Provision all new Neptune DB clusters with **encryption at rest** and prefer **Customer-Managed Keys (CMK)** for key ownership and auditability.\n\nEnforce **least privilege** on KMS keys, implement key lifecycle practices (rotation, revocation) and ensure backups/snapshots remain encrypted to prevent exposure.'
    },
    'neptune_cluster_uses_public_subnet': {
        "title": 'Neptune cluster is not using public subnets',
        "severity": 'Medium',
        "description": 'Neptune cluster is associated with one or more **public subnets**.',
        "service": 'neptune',
        "recommendation": 'Place Neptune clusters in **private subnets** and remove public routability to reduce attack surface.\n\n- Apply **least privilege** and network segmentation\n- Restrict inbound access with scoped network controls and minimal trusted paths\n- Enforce logging, monitoring, and private connectivity for administrative and application access'
    },
    'networkfirewall_deletion_protection': {
        "title": 'Network Firewall has deletion protection enabled',
        "severity": 'Medium',
        "description": '**AWS Network Firewall firewalls** have **deletion protection** enabled (`DeleteProtection=true`).',
        "service": 'networkfirewall',
        "recommendation": 'Enable **deletion protection** on every firewall (`DeleteProtection=true`). Enforce **least privilege** to prevent delete actions, require **change approval** for firewall modifications, and implement guardrails with policy-as-code. Apply **defense in depth** so alternate controls contain traffic if a firewall is altered.'
    },
    'networkfirewall_in_all_vpc': {
        "title": 'VPC has Network Firewall enabled',
        "severity": 'Medium',
        "description": '**VPCs** with an **AWS Network Firewall** associated to the same VPC to inspect and filter network traffic.\n\nIdentifies VPCs that do not have a Network Firewall resource linked to them.',
        "service": 'networkfirewall',
        "recommendation": 'Deploy **AWS Network Firewall** in each VPC or centralize inspection through a dedicated hub VPC.\n\nAdopt a `default-deny` posture with least-privilege rules, restrict egress to required destinations, segment workloads (**defense in depth**, **zero trust**), and enable logging to monitor and tune network policies.'
    },
    'networkfirewall_logging_enabled': {
        "title": 'Network Firewall has logging enabled',
        "severity": 'High',
        "description": '**AWS Network Firewall** has stateful engine logging configured with at least one log type (`FLOW`, `ALERT`, or `TLS`) and an active log destination',
        "service": 'networkfirewall',
        "recommendation": 'Enable comprehensive firewall logging and send `FLOW`, `ALERT`, and *when applicable* `TLS` events to a centralized, tamper-resistant destination. Apply **least privilege** to writers/readers, enforce **encryption** and **retention**, and integrate alerts with monitoring for **defense in depth**.'
    },
    'networkfirewall_multi_az': {
        "title": 'Network Firewall firewall is deployed across multiple Availability Zones',
        "severity": 'High',
        "description": '**AWS Network Firewall firewalls** are assessed for **multi-AZ deployment**, expecting subnet mappings in more than one Availability Zone.\n\nA configuration with only one subnet mapping indicates a single-AZ firewall.',
        "service": 'networkfirewall',
        "recommendation": 'Deploy firewalls across `>=2` AZs with a dedicated subnet in each used AZ. Maintain per-AZ, symmetric routing to the local endpoint to preserve stateful inspection. Apply **defense in depth** and automate drift controls and AZ failover tests to sustain resilience.'
    },
    'networkfirewall_policy_default_action_fragmented_packets': {
        "title": 'Network Firewall policy drops or forwards fragmented packets by default',
        "severity": 'High',
        "description": '**Network Firewall policies** are assessed for the `StatelessFragmentDefaultActions` setting to confirm **fragmented UDP packets** use `aws:drop` or `aws:forward_to_sfe`.',
        "service": 'networkfirewall',
        "recommendation": 'Set `StatelessFragmentDefaultActions` to `aws:drop` or `aws:forward_to_sfe` so fragments are blocked or sent for **stateful inspection**. Apply **least privilege** on traffic flows, use **defense in depth** with rule groups, and monitor logs for anomalous fragmentation.'
    },
    'networkfirewall_policy_default_action_full_packets': {
        "title": 'Network Firewall firewall policy default stateless action for full packets is drop or forward',
        "severity": 'High',
        "description": '**AWS Network Firewall policies** define a **stateless default action** for full packets. This evaluates whether unmatched packets are handled by `aws:drop` or `aws:forward_to_sfe`, meaning they are either discarded or sent to the stateful engine rather than allowed to pass.',
        "service": 'networkfirewall',
        "recommendation": 'Enforce a **deny-by-default** posture: set the stateless default for full packets to `aws:drop` or `aws:forward_to_sfe`. Use explicit allow rules, layer **stateful inspection**, and maintain logging and reviews to support **defense in depth** and **least privilege**.'
    },
    'networkfirewall_policy_rule_group_associated': {
        "title": 'Network Firewall policy has at least one rule group associated',
        "severity": 'High',
        "description": 'Network Firewall policies have one or more **stateful** or **stateless rule groups** associated to define packet inspection and handling.\n\nPolicies with no rule groups are identified.',
        "service": 'networkfirewall',
        "recommendation": 'Associate appropriate **stateful** and **stateless rule groups** with every policy.\n- Enforce a **deny-by-default** posture (least privilege)\n- Use vetted managed rule groups as a baseline, then tailor to workloads\n- Review and test regularly; version rules, monitor logs, and require change control'
    },
    'opensearch_service_domains_access_control_enabled': {
        "title": 'Check if Amazon Elasticsearch/Opensearch Service domains have fine grained access control enabled',
        "severity": 'High',
        "description": 'Check if Amazon Elasticsearch/Opensearch Service domains have fine grained access control enabled',
        "service": 'opensearch',
        "recommendation": 'Enable fine grained access control for your OpenSearch domains'
    },
    'opensearch_service_domains_audit_logging_enabled': {
        "title": 'Check if Amazon Elasticsearch/Opensearch Service domains have audit logging enabled',
        "severity": 'Low',
        "description": 'Check if Amazon Elasticsearch/Opensearch Service domains have audit logging enabled',
        "service": 'opensearch',
        "recommendation": 'Make sure you are logging information about Amazon Elasticsearch Service operations.'
    },
    'opensearch_service_domains_cloudwatch_logging_enabled': {
        "title": 'Check if Amazon Elasticsearch/Opensearch Service domains have logging enabled',
        "severity": 'Medium',
        "description": 'Check if Amazon Elasticsearch/Opensearch Service domains have logging enabled',
        "service": 'opensearch',
        "recommendation": 'Enable Elasticsearch/Opensearch log. Create use cases for them. Using audit logs check for access denied events.'
    },
    'opensearch_service_domains_encryption_at_rest_enabled': {
        "title": 'Check if Amazon Elasticsearch/Opensearch Service domains have encryption at-rest enabled',
        "severity": 'Medium',
        "description": 'Check if Amazon Elasticsearch/Opensearch Service domains have encryption at-rest enabled',
        "service": 'opensearch',
        "recommendation": 'Enable encryption at rest using AWS KMS to store and manage your encryption keys and the Advanced Encryption Standard algorithm with 256-bit keys (AES-256) to perform the encryption.'
    },
    'opensearch_service_domains_fault_tolerant_data_nodes': {
        "title": 'Ensure Elasticsearch/Opensearch domains have fault-tolerant data nodes.',
        "severity": 'Medium',
        "description": 'This control checks whether Elasticsearch/Opensearch domains are fault-tolerant with at least three data nodes and cross-zone replication (Zone Awareness) enabled.',
        "service": 'opensearch',
        "recommendation": 'Modify the Elasticsearch/Opensearch domain to ensure at least three data nodes and enable cross-zone replication (Zone Awareness) for high availability and fault tolerance.'
    },
    'opensearch_service_domains_fault_tolerant_master_nodes': {
        "title": 'OpenSearch Service Domain should have at least three dedicated master nodes',
        "severity": 'Medium',
        "description": 'OpenSearch Service uses dedicated master nodes to increase cluster stability. A minimum of three dedicated master nodes is recommended to ensure high availability.',
        "service": 'opensearch',
        "recommendation": 'Ensure that your OpenSearch Service domain has at least three dedicated master nodes'
    },
    'opensearch_service_domains_https_communications_enforced': {
        "title": 'Check if Amazon Elasticsearch/Opensearch Service domains have enforce HTTPS enabled',
        "severity": 'Medium',
        "description": 'Check if Amazon Elasticsearch/Opensearch Service domains have enforce HTTPS enabled',
        "service": 'opensearch',
        "recommendation": "When creating ES Domains, enable 'Require HTTPS fo all traffic to the domain'"
    },
    'opensearch_service_domains_internal_user_database_enabled': {
        "title": 'Check if Amazon Elasticsearch/Opensearch Service domains have internal user database enabled',
        "severity": 'Medium',
        "description": 'Check if Amazon Elasticsearch/Opensearch Service domains have internal user database enabled',
        "service": 'opensearch',
        "recommendation": 'Remove users from internal user database and uso Cognito instead.'
    },
    'opensearch_service_domains_node_to_node_encryption_enabled': {
        "title": 'Check if Amazon Elasticsearch/Opensearch Service domains have node-to-node encryption enabled',
        "severity": 'Medium',
        "description": 'Check if Amazon Elasticsearch/Opensearch Service domains have node-to-node encryption enabled',
        "service": 'opensearch',
        "recommendation": 'Node-to-node encryption on new domains requires Elasticsearch 6.0 or later. Enabling the feature on existing domains requires Elasticsearch 6.7 or later. Choose the existing domain in the AWS console, Actions, and Modify encryption.'
    },
    'opensearch_service_domains_not_publicly_accessible': {
        "title": 'Check if Amazon Opensearch/Elasticsearch domains are publicly accessible',
        "severity": 'Critical',
        "description": 'Check if Amazon Opensearch/Elasticsearch domains are publicly accessible via their access policies.',
        "service": 'opensearch',
        "recommendation": "Modify the access policy attached to your Amazon OpenSearch domain and replace the 'Principal' element value (i.e. '*') with the ARN of the trusted AWS account. You can also add a Condition clause to the policy statement to limit the domain access to a specific (trusted) IP address/IP range only."
    },
    'opensearch_service_domains_updated_to_the_latest_service_software_version': {
        "title": 'Check if Amazon Elasticsearch/Opensearch Service domains have updates available',
        "severity": 'Low',
        "description": 'Check if Amazon Elasticsearch/Opensearch Service domains have updates available',
        "service": 'opensearch',
        "recommendation": 'The Notifications panel in the console is the easiest way to see if an update is available or check the status of an update. You can also receive these notifications through Amazon EventBridge. If you take no action on required updates, Amazon ES still updates your domain service software automatically after a certain timeframe (typically two weeks). In this situation, Amazon ES sends notifications when it starts the update and when the update is complete.'
    },
    'opensearch_service_domains_use_cognito_authentication_for_kibana': {
        "title": 'Check if Amazon Elasticsearch/Opensearch Service domains has either Amazon Cognito or SAML authentication for Kibana enabled',
        "severity": 'High',
        "description": 'Check if Amazon Elasticsearch/Opensearch Service domains has Amazon Cognito or SAML authentication for Kibana enabled',
        "service": 'opensearch',
        "recommendation": 'If you do not configure Amazon Cognito or SAML authentication, you can still protect Kibana using an IP-based access policy and a proxy server or HTTP basic authentication.'
    },
    'organizations_account_part_of_organizations': {
        "title": 'Check if account is part of an AWS Organizations',
        "severity": 'Medium',
        "description": 'Ensure that AWS Organizations service is currently in use.',
        "service": 'organizations',
        "recommendation": 'Create or Join an AWS Organization'
    },
    'organizations_delegated_administrators': {
        "title": 'Check if AWS Organizations delegated administrators are trusted',
        "severity": 'High',
        "description": 'This check verify if there are AWS Organizations delegated administrators and if they are trusted (you can define your trusted delegated administrator in Prowler configuration)',
        "service": 'organizations',
        "recommendation": 'Review delegated administrators'
    },
    'organizations_opt_out_ai_services_policy': {
        "title": 'Ensure that AWS Organizations opt-out of AI services policy is enabled and disallow child-accounts to overwrite this policy.',
        "severity": 'Low',
        "description": 'This control checks whether the AWS Organizations opt-out of AI services policy is enabled and whether child-accounts are disallowed to overwrite this policy. The control fails if the policy is not enabled or if child-accounts are not disallowed to overwrite this policy.',
        "service": 'organizations',
        "recommendation": 'Artificial Intelligence (AI) services opt-out policies enable you to control whether AWS AI services can store and use your content. Enable the AWS Organizations opt-out of AI services policy and disallow child-accounts to overwrite this policy.'
    },
    'organizations_scp_check_deny_regions': {
        "title": 'Check if AWS Regions are restricted with SCP policies',
        "severity": 'Low',
        "description": 'As best practice, AWS Regions should be restricted and only allow the ones that are needed.',
        "service": 'organizations',
        "recommendation": 'Restrict AWS Regions using SCP policies.'
    },
    'organizations_tags_policies_enabled_and_attached': {
        "title": 'Check if an AWS Organization has tags policies enabled and attached.',
        "severity": 'Medium',
        "description": 'Check if an AWS Organization has tags policies enabled and attached.',
        "service": 'organizations',
        "recommendation": 'Enable and attach AWS Organizations tags policies.'
    },
    'rds_cluster_backtrack_enabled': {
        "title": 'Check if RDS Aurora MySQL Clusters have backtrack enabled.',
        "severity": 'Medium',
        "description": 'Ensure that the Backtrack feature is enabled for your Amazon Aurora (with MySQL compatibility) database clusters in order to backtrack your clusters to a specific time, without using backups. Backtrack is an Amazon RDS feature that allows you to specify the amount of time that an Aurora MySQL database cluster needs to retain change records, in order to have a fast way to recover from user errors, such as dropping the wrong table or deleting the wrong row by moving your MySQL database to a prior point in time without the need to restore from a recent backup.',
        "service": 'rds',
        "recommendation": 'Backups help you to recover more quickly from a security incident. They also strengthens the resilience of your systems. Aurora backtracking reduces the time to recover a database to a point in time. It does not require a database restore to do so. You cannot enable backtracking on an existing cluster. Instead, you can create a clone that has backtracking enabled.'
    },
    'rds_cluster_copy_tags_to_snapshots': {
        "title": 'Check if RDS DB clusters have copy tags to snapshots enabled',
        "severity": 'Low',
        "description": 'Check if RDS DB clusters have copy tags to snapshots enabled, Aurora instances do not support this feature at instance level so those who are clustered will be scan by this check.',
        "service": 'rds',
        "recommendation": 'Ensure that the `CopyTagsToSnapshot` setting is enabled for all RDS clusters to propagate cluster tags to their snapshots for improved tracking and compliance.'
    },
    'rds_cluster_critical_event_subscription': {
        "title": 'Check if RDS Cluster critical events are subscribed.',
        "severity": 'Low',
        "description": 'Ensure that Amazon RDS event notification subscriptions are enabled for database cluster events, particularly maintenance and failure.',
        "service": 'rds',
        "recommendation": 'To subscribe to RDS cluster event notifications, see Subscribing to Amazon RDS event notification in the Amazon RDS User Guide.'
    },
    'rds_cluster_default_admin': {
        "title": 'Ensure that your Amazon RDS clusters are not using the default master username.',
        "severity": 'Medium',
        "description": 'Ensure that your Amazon RDS clusters are not using the default master username.',
        "service": 'rds',
        "recommendation": 'To change the master username configured for your Amazon RDS database clusters you must re-create them and migrate the existing data.'
    },
    'rds_cluster_deletion_protection': {
        "title": 'Check if RDS clusters have deletion protection enabled.',
        "severity": 'Low',
        "description": 'Check if RDS clusters have deletion protection enabled.',
        "service": 'rds',
        "recommendation": 'Enable deletion protection using the AWS Management Console for production DB clusters.'
    },
    'rds_cluster_iam_authentication_enabled': {
        "title": 'Check if RDS clusters have IAM authentication enabled.',
        "severity": 'Medium',
        "description": 'Check if RDS clusters have IAM authentication enabled.',
        "service": 'rds',
        "recommendation": 'Enable IAM authentication for supported RDS clusters.'
    },
    'rds_cluster_integration_cloudwatch_logs': {
        "title": 'Check if RDS cluster is integrated with CloudWatch Logs.',
        "severity": 'Medium',
        "description": 'Check if RDS cluster is integrated with CloudWatch Logs. The types valid are Aurora MySQL, Aurora PostgreSQL, MySQL, PostgreSQL.',
        "service": 'rds',
        "recommendation": 'Use CloudWatch Logs to perform real-time analysis of the log data. Create alarms and view metrics.'
    },
    'rds_cluster_minor_version_upgrade_enabled': {
        "title": 'Ensure RDS clusters have minor version upgrade enabled.',
        "severity": 'Medium',
        "description": 'Ensure RDS clusters have minor version upgrade enabled.',
        "service": 'rds',
        "recommendation": 'Enable auto minor version upgrade for all databases and environments.'
    },
    'rds_cluster_multi_az': {
        "title": 'Check if RDS clusters have multi-AZ enabled.',
        "severity": 'Medium',
        "description": 'Check if RDS clusters have multi-AZ enabled.',
        "service": 'rds',
        "recommendation": 'Enable multi-AZ deployment for production databases.'
    },
    'rds_cluster_non_default_port': {
        "title": 'Check if RDS clusters are using non-default ports.',
        "severity": 'Low',
        "description": 'Checks if an cluster uses a port other than the default port of the database engine. The control fails if the RDS cluster uses the default port.',
        "service": 'rds',
        "recommendation": 'Modify the RDS cluster to use a non-default port, and ensure that the security group permits access to the new port.'
    },
    'rds_cluster_protected_by_backup_plan': {
        "title": 'Check if RDS clusters are protected by a backup plan.',
        "severity": 'Medium',
        "description": 'Check if RDS clusters are protected by a backup plan.',
        "service": 'rds',
        "recommendation": 'Create a backup plan for the RDS cluster to protect it from data loss, accidental deletion, or corruption.'
    },
    'rds_cluster_storage_encrypted': {
        "title": 'Check if RDS clusters storage is encrypted.',
        "severity": 'Medium',
        "description": 'Check if RDS clusters storage is encrypted.',
        "service": 'rds',
        "recommendation": 'Enable Encryption. Use a CMK where possible. It will provide additional management and privacy benefits.'
    },
    'rds_instance_backup_enabled': {
        "title": 'Check if RDS instances have backup enabled.',
        "severity": 'Medium',
        "description": 'Check if RDS instances have backup enabled.',
        "service": 'rds',
        "recommendation": 'Enable automated backup for production data. Define a retention period and periodically test backup restoration. A Disaster Recovery process should be in place to govern Data Protection approach.'
    },
    'rds_instance_certificate_expiration': {
        "title": 'Ensure that the SSL/TLS certificates configured for your Amazon RDS are not expired.',
        "severity": 'High',
        "description": 'To maintain Amazon RDS database security and avoid interruption of the applications that are using RDS and/or Aurora databases, rotate the required SSL/TLS certificates and update the deprecated Certificate Authority (CA) certificates at the Amazon RDS instance level.',
        "service": 'rds',
        "recommendation": 'To maintain Amazon RDS database security and avoid interruption of the applications that are using RDS and/or Aurora databases, rotate the required SSL/TLS certificates and update the deprecated Certificate Authority (CA) certificates at the Amazon RDS instance level.'
    },
    'rds_instance_copy_tags_to_snapshots': {
        "title": 'Check if RDS DB instances have copy tags to snapshots enabled',
        "severity": 'Low',
        "description": 'Check if RDS DB instances have copy tags to snapshots enabled, Aurora instances can not have this feature enabled at this level, they will have it at cluster level',
        "service": 'rds',
        "recommendation": 'Ensure that the `CopyTagsToSnapshot` setting is enabled for all RDS instances to propagate instance tags to their snapshots for improved tracking and compliance.'
    },
    'rds_instance_critical_event_subscription': {
        "title": 'Check if RDS Instances events are subscribed.',
        "severity": 'Low',
        "description": 'Ensure that Amazon RDS event notification subscriptions are enabled for database database events, particularly maintenance, configuration change and failure.',
        "service": 'rds',
        "recommendation": 'To subscribe to RDS instance event notifications, see Subscribing to Amazon RDS event notification in the Amazon RDS User Guide.'
    },
    'rds_instance_default_admin': {
        "title": 'Ensure that your Amazon RDS instances are not using the default master username.',
        "severity": 'Medium',
        "description": 'Ensure that your Amazon RDS instances are not using the default master username.',
        "service": 'rds',
        "recommendation": 'To change the master username configured for your Amazon RDS database instances you must re-create them and migrate the existing data.'
    },
    'rds_instance_deletion_protection': {
        "title": 'Check if RDS instances have deletion protection enabled.',
        "severity": 'Medium',
        "description": 'Check if RDS instances have deletion protection enabled.',
        "service": 'rds',
        "recommendation": 'Enable deletion protection using the AWS Management Console for production DB instances.'
    },
    'rds_instance_deprecated_engine_version': {
        "title": 'Check if RDS instance is using a supported engine version',
        "severity": 'Medium',
        "description": 'Check if RDS is using a supported engine version for MariaDB, MySQL and PostgreSQL',
        "service": 'rds',
        "recommendation": 'Ensure all the RDS instances are using a supported engine version'
    },
    'rds_instance_enhanced_monitoring_enabled': {
        "title": 'Check if RDS instances has enhanced monitoring enabled.',
        "severity": 'Low',
        "description": 'Check if RDS instances has enhanced monitoring enabled.',
        "service": 'rds',
        "recommendation": 'To use Enhanced Monitoring, you must create an IAM role, and then enable Enhanced Monitoring.'
    },
    'rds_instance_event_subscription_parameter_groups': {
        "title": 'Check if RDS Parameter Group events are subscribed.',
        "severity": 'Low',
        "description": 'Ensure that Amazon RDS event notification subscriptions are enabled for database parameter groups events.',
        "service": 'rds',
        "recommendation": 'To subscribe to RDS instance event notifications, see Subscribing to Amazon RDS event notification in the Amazon RDS User Guide.'
    },
    'rds_instance_event_subscription_security_groups': {
        "title": 'Check if RDS Security Group events are subscribed.',
        "severity": 'Medium',
        "description": 'Ensure that Amazon RDS event notification subscriptions are enabled for database security groups events.',
        "service": 'rds',
        "recommendation": 'To subscribe to RDS instance event notifications, see Subscribing to Amazon RDS event notification in the Amazon RDS User Guide.'
    },
    'rds_instance_iam_authentication_enabled': {
        "title": 'Check if RDS instances have IAM authentication enabled.',
        "severity": 'Medium',
        "description": 'Check if RDS instances have IAM authentication enabled.',
        "service": 'rds',
        "recommendation": 'Enable IAM authentication for supported RDS instances.'
    },
    'rds_instance_inside_vpc': {
        "title": 'Check if RDS instances are deployed within a VPC.',
        "severity": 'High',
        "description": 'Check if RDS instances are deployed within a VPC.',
        "service": 'rds',
        "recommendation": 'Ensure that your RDS instances are deployed within a VPC to provide an additional layer of security to your database instances.'
    },
    'rds_instance_integration_cloudwatch_logs': {
        "title": 'Check if RDS instances is integrated with CloudWatch Logs.',
        "severity": 'Medium',
        "description": 'Check if RDS instances is integrated with CloudWatch Logs.',
        "service": 'rds',
        "recommendation": 'Use CloudWatch Logs to perform real-time analysis of the log data. Create alarms and view metrics.'
    },
    'rds_instance_minor_version_upgrade_enabled': {
        "title": 'Ensure RDS instances have minor version upgrade enabled.',
        "severity": 'Low',
        "description": 'Ensure RDS instances have minor version upgrade enabled.',
        "service": 'rds',
        "recommendation": 'Enable auto minor version upgrade for all databases and environments.'
    },
    'rds_instance_multi_az': {
        "title": 'Check if RDS instances have multi-AZ enabled.',
        "severity": 'Medium',
        "description": 'Check if RDS instances have multi-AZ enabled.',
        "service": 'rds',
        "recommendation": 'Enable multi-AZ deployment for production databases.'
    },
    'rds_instance_no_public_access': {
        "title": 'Ensure there are no Public Accessible RDS instances.',
        "severity": 'Critical',
        "description": 'Ensure there are no Public Accessible RDS instances.',
        "service": 'rds',
        "recommendation": 'Using an AWS Config rule check for RDS public instances periodically and check there is a business reason for it.'
    },
    'rds_instance_non_default_port': {
        "title": 'Check if RDS instances are using non-default ports.',
        "severity": 'Low',
        "description": 'Checks if an instance uses a port other than the default port of the database engine. The control fails if the RDS instance uses the default port.',
        "service": 'rds',
        "recommendation": 'Modify the RDS instance to use a non-default port, and ensure that the security group permits access to the new port.'
    },
    'rds_instance_protected_by_backup_plan': {
        "title": 'Check if RDS instances are protected by a backup plan.',
        "severity": 'Medium',
        "description": 'Check if RDS instances are protected by a backup plan.',
        "service": 'rds',
        "recommendation": 'Create a backup plan for the RDS instance to protect it from data loss, accidental deletion, or corruption.'
    },
    'rds_instance_storage_encrypted': {
        "title": 'Check if RDS instances storage is encrypted.',
        "severity": 'Medium',
        "description": 'Check if RDS instances storage is encrypted.',
        "service": 'rds',
        "recommendation": 'Enable Encryption. Use a CMK where possible. It will provide additional management and privacy benefits.'
    },
    'rds_instance_transport_encrypted': {
        "title": 'Check if RDS instances enforce SSL/TLS encryption for client connections (Microsoft SQL Server, PostgreSQL, MySQL, MariaDB, Aurora PostgreSQL, and Aurora MySQL).',
        "severity": 'High',
        "description": 'For SQL Server, PostgreSQL, and Aurora PostgreSQL databases, if the `rds.force_ssl` parameter value is set to 0, SSL/TLS connections are not enforced. For MySQL, Aurora MySQL, and MariaDB databases, if the `require_secure_transport` parameter value is set to OFF, SSL/TLS connections are not enforced. Enforcing SSL/TLS ensures that all client connections to RDS instances are encrypted, protecting sensitive information in transit.',
        "service": 'rds',
        "recommendation": 'Ensure that instances provisioned with Amazon RDS enforce SSL/TLS for client connections to meet security and compliance requirements.'
    },
    'rds_snapshots_encrypted': {
        "title": 'Check if RDS Snapshots and Cluster Snapshots are encrypted.',
        "severity": 'Medium',
        "description": 'Check if RDS Snapshots and Cluster Snapshots are encrypted.',
        "service": 'rds',
        "recommendation": 'When working with production databases that hold sensitive and critical data, it is strongly recommended to implement encryption at rest and protect your data from attackers or unauthorized personnel. '
    },
    'rds_snapshots_public_access': {
        "title": 'Check if RDS Snapshots and Cluster Snapshots are public.',
        "severity": 'Critical',
        "description": 'Check if RDS Snapshots and Cluster Snapshots are public.',
        "service": 'rds',
        "recommendation": 'Use AWS Config to identify any snapshot that is public.'
    },
    'redshift_cluster_audit_logging': {
        "title": 'Check if Redshift cluster has audit logging enabled',
        "severity": 'Medium',
        "description": 'Check if Redshift cluster has audit logging enabled',
        "service": 'redshift',
        "recommendation": 'Enable logs. Create an S3 lifecycle policy. Define use cases, metrics and automated responses where applicable.'
    },
    'redshift_cluster_automated_snapshot': {
        "title": 'Check if Redshift Clusters have automated snapshots enabled',
        "severity": 'Medium',
        "description": 'Check if Redshift Clusters have automated snapshots enabled',
        "service": 'redshift',
        "recommendation": 'Enable automated backup for production data. Define a retention period and periodically test backup restoration. A Disaster Recovery process should be in place to govern Data Protection approach'
    },
    'redshift_cluster_automatic_upgrades': {
        "title": 'Check for Redshift Automatic Version Upgrade',
        "severity": 'High',
        "description": 'Check for Redshift Automatic Version Upgrade',
        "service": 'redshift',
        "recommendation": 'Enabled AutomaticVersionUpgrade on Redshift Cluster'
    },
    'redshift_cluster_encrypted_at_rest': {
        "title": 'Check if Redshift clusters are encrypted at rest.',
        "severity": 'Medium',
        "description": "This control checks whether Amazon Redshift clusters are encrypted at rest. The control fails if a Redshift cluster isn't encrypted at rest.",
        "service": 'redshift',
        "recommendation": 'Enable encryption at rest for your Redshift clusters using KMS to protect sensitive data from unauthorized access.'
    },
    'redshift_cluster_enhanced_vpc_routing': {
        "title": 'Check if Redshift clusters are using enhanced VPC routing.',
        "severity": 'Medium',
        "description": 'This control checks whether an Amazon Redshift cluster has EnhancedVpcRouting enabled. Enhanced VPC routing forces all COPY and UNLOAD traffic between the cluster and data repositories to go through your VPC, allowing you to use VPC security features such as security groups and network access control lists.',
        "service": 'redshift',
        "recommendation": 'Enable enhanced VPC routing for your Redshift clusters to enforce network traffic through your VPC and apply additional security controls.'
    },
    'redshift_cluster_in_transit_encryption_enabled': {
        "title": 'Check if connections to Amazon Redshift clusters are encrypted in transit.',
        "severity": 'Medium',
        "description": "This control checks whether connections to Amazon Redshift clusters are required to use encryption in transit. The control fails if the Redshift cluster parameter 'require_SSL' isn't set to True.",
        "service": 'redshift',
        "recommendation": "Ensure that connections to Amazon Redshift clusters use encryption in transit by setting the 'require_ssl' parameter to True."
    },
    'redshift_cluster_multi_az_enabled': {
        "title": 'Check if Redshift clusters have Multi-AZ enabled.',
        "severity": 'Medium',
        "description": 'This control checks whether Amazon Redshift clusters have Multi-AZ enabled.',
        "service": 'redshift',
        "recommendation": 'Configure Amazon Redshift with Multi-AZ deployments.'
    },
    'redshift_cluster_non_default_database_name': {
        "title": 'Check if Redshift clusters are using the default database name.',
        "severity": 'Medium',
        "description": "This control checks whether an Amazon Redshift cluster has changed the database name from its default value. The control fails if the database name is set to 'dev'.",
        "service": 'redshift',
        "recommendation": "Create a new Redshift cluster with a unique database name to replace the default 'dev' database name."
    },
    'redshift_cluster_non_default_username': {
        "title": 'Check if Amazon Redshift clusters are using the default Admin username.',
        "severity": 'Medium',
        "description": "This control checks whether an Amazon Redshift cluster has changed the admin username from its default value. The control fails if the admin username is set to 'awsuser'.",
        "service": 'redshift',
        "recommendation": 'Change the default admin username by creating a new Redshift cluster with a unique admin username.'
    },
    'redshift_cluster_public_access': {
        "title": 'Check for Publicly Accessible Redshift Clusters',
        "severity": 'High',
        "description": 'Check for Publicly Accessible Redshift Clusters',
        "service": 'redshift',
        "recommendation": 'List all shared Redshift clusters and make sure there is a business reason for them.'
    },
    'resourceexplorer2_indexes_found': {
        "title": 'Resource Explorer Indexes Found',
        "severity": 'Low',
        "description": 'Resource Explorer Indexes Found',
        "service": 'resourceexplorer2',
        "recommendation": 'Create indexes'
    },
    'route53_dangling_ip_subdomain_takeover': {
        "title": 'Check if Route53 Records contains dangling IPs.',
        "severity": 'High',
        "description": 'Check if Route53 Records contains dangling IPs.',
        "service": 'route53',
        "recommendation": 'Ensure that any dangling DNS records are deleted from your Amazon Route 53 public hosted zones in order to maintain the integrity and authenticity of your domains/subdomains and to protect against domain hijacking attacks.'
    },
    'route53_domains_privacy_protection_enabled': {
        "title": 'Enable Privacy Protection for for a Route53 Domain.',
        "severity": 'Medium',
        "description": 'Enable Privacy Protection for for a Route53 Domain.',
        "service": 'route53',
        "recommendation": 'Ensure default Privacy is enabled.'
    },
    'route53_domains_transferlock_enabled': {
        "title": 'Enable Transfer Lock for a Route53 Domain.',
        "severity": 'Medium',
        "description": 'Enable Transfer Lock for a Route53 Domain.',
        "service": 'route53',
        "recommendation": 'Ensure transfer lock is enabled.'
    },
    'route53_public_hosted_zones_cloudwatch_logging_enabled': {
        "title": 'Check if Route53 public hosted zones are logging queries to CloudWatch Logs.',
        "severity": 'Medium',
        "description": 'Check if Route53 public hosted zones are logging queries to CloudWatch Logs.',
        "service": 'route53',
        "recommendation": 'Enable CloudWatch logs and define metrics and uses cases for the events recorded.'
    },
    's3_access_point_public_access_block': {
        "title": 'Block Public Access Settings enabled on Access Points.',
        "severity": 'Critical',
        "description": 'Ensures that public access is blocked on S3 Access Points.',
        "service": 's3',
        "recommendation": 'Ensure S3 access points are private by default, applying strict access controls, and regularly auditing permissions to prevent unauthorized public access.'
    },
    's3_account_level_public_access_blocks': {
        "title": 'Check S3 Account Level Public Access Block.',
        "severity": 'High',
        "description": 'Check S3 Account Level Public Access Block.',
        "service": 's3',
        "recommendation": 'You can enable Public Access Block at the account level to prevent the exposure of your data stored in S3.'
    },
    's3_bucket_acl_prohibited': {
        "title": 'Check if S3 buckets have ACLs enabled',
        "severity": 'Medium',
        "description": 'Check if S3 buckets have ACLs enabled',
        "service": 's3',
        "recommendation": 'Ensure that S3 ACLs are disabled (BucketOwnerEnforced). Use IAM policies and bucket policies to manage access.'
    },
    's3_bucket_cross_account_access': {
        "title": 'Ensure that general-purpose bucket policies restrict access to other AWS accounts.',
        "severity": 'High',
        "description": 'This check verifies that S3 bucket policies are configured in a way that limits access to the intended AWS accounts only, preventing unauthorized access by external or unintended accounts.',
        "service": 's3',
        "recommendation": 'Review and update your S3 bucket policies to remove permissions that grant external AWS accounts access to critical actions and implement least privilege principles to ensure sensitive operations are restricted to trusted accounts only'
    },
    's3_bucket_cross_region_replication': {
        "title": 'Check if S3 buckets use cross region replication.',
        "severity": 'Low',
        "description": 'Verifying whether S3 buckets have cross-region replication enabled, ensuring data redundancy and availability across multiple AWS regions',
        "service": 's3',
        "recommendation": 'Ensure that S3 buckets have cross region replication.'
    },
    's3_bucket_default_encryption': {
        "title": 'Check if S3 buckets have default encryption (SSE) enabled or use a bucket policy to enforce it.',
        "severity": 'Medium',
        "description": 'Check if S3 buckets have default encryption (SSE) enabled or use a bucket policy to enforce it.',
        "service": 's3',
        "recommendation": 'Ensure that S3 buckets have encryption at rest enabled.'
    },
    's3_bucket_event_notifications_enabled': {
        "title": 'Check if S3 buckets have event notifications enabled.',
        "severity": 'Medium',
        "description": 'Ensure whether S3 buckets have event notifications enabled.',
        "service": 's3',
        "recommendation": 'Enable event notifications for all S3 general-purpose buckets to monitor important events such as object creation, deletion, tagging, and lifecycle events, ensuring visibility and quick action on relevant changes.'
    },
    's3_bucket_kms_encryption': {
        "title": 'Check if S3 buckets have KMS encryption enabled.',
        "severity": 'Medium',
        "description": 'Check if S3 buckets have KMS encryption enabled.',
        "service": 's3',
        "recommendation": 'Ensure that S3 buckets have encryption at rest enabled using KMS.'
    },
    's3_bucket_level_public_access_block': {
        "title": 'Check S3 Bucket Level Public Access Block.',
        "severity": 'Medium',
        "description": 'Check S3 Bucket Level Public Access Block.',
        "service": 's3',
        "recommendation": 'You can enable Public Access Block at the bucket level to prevent the exposure of your data stored in S3.'
    },
    's3_bucket_lifecycle_enabled': {
        "title": 'Check if S3 buckets have a Lifecycle configuration enabled',
        "severity": 'Low',
        "description": 'Check if S3 buckets have Lifecycle configuration enabled.',
        "service": 's3',
        "recommendation": 'Enable lifecycle policies on your S3 buckets to automatically manage the transition and expiration of data.'
    },
    's3_bucket_no_mfa_delete': {
        "title": 'Check if S3 bucket MFA Delete is not enabled.',
        "severity": 'Medium',
        "description": 'Check if S3 bucket MFA Delete is not enabled.',
        "service": 's3',
        "recommendation": 'Adding MFA delete to an S3 bucket, requires additional authentication when you change the version state of your bucket or you delete and object version adding another layer of security in the event your security credentials are compromised or unauthorized access is granted.'
    },
    's3_bucket_object_lock': {
        "title": 'Check if S3 buckets have object lock enabled',
        "severity": 'Low',
        "description": 'Check if S3 buckets have object lock enabled',
        "service": 's3',
        "recommendation": 'Ensure that your Amazon S3 buckets have Object Lock feature enabled in order to prevent the objects they store from being deleted.'
    },
    's3_bucket_object_versioning': {
        "title": 'Check if S3 buckets have object versioning enabled',
        "severity": 'Medium',
        "description": 'Check if S3 buckets have object versioning enabled',
        "service": 's3',
        "recommendation": 'Configure versioning using the Amazon console or API for buckets with sensitive information that is changing frequently, and backup may not be enough to capture all the changes.'
    },
    's3_bucket_policy_public_write_access': {
        "title": 'Check if S3 buckets have policies which allow WRITE access.',
        "severity": 'Critical',
        "description": 'Check if S3 buckets have policies which allow WRITE access.',
        "service": 's3',
        "recommendation": 'Ensure proper bucket policy is in place with the least privilege principle applied.'
    },
    's3_bucket_public_access': {
        "title": 'Ensure there are no S3 buckets open to Everyone or Any AWS user.',
        "severity": 'Critical',
        "description": 'Ensure there are no S3 buckets open to Everyone or Any AWS user.',
        "service": 's3',
        "recommendation": 'You can enable block public access settings only for access points, buckets and AWS accounts. Amazon S3 does not support block public access settings on a per-object basis. When you apply block public access settings to an account, the settings apply to all AWS Regions globally. The settings might not take effect in all Regions immediately or simultaneously, but they eventually propagate to all Regions.'
    },
    's3_bucket_public_list_acl': {
        "title": 'Ensure there are no S3 buckets listable by Everyone or Any AWS customer.',
        "severity": 'Critical',
        "description": 'Ensure there are no S3 buckets listable by Everyone or Any AWS customer.',
        "service": 's3',
        "recommendation": 'You can enable block public access settings only for access points, buckets and AWS accounts. Amazon S3 does not support block public access settings on a per-object basis. When you apply block public access settings to an account, the settings apply to all AWS Regions globally. The settings might not take effect in all Regions immediately or simultaneously, but they eventually propagate to all Regions.'
    },
    's3_bucket_public_write_acl': {
        "title": 'Ensure there are no S3 buckets writable by Everyone or Any AWS customer.',
        "severity": 'Critical',
        "description": 'Ensure there are no S3 buckets writable by Everyone or Any AWS customer.',
        "service": 's3',
        "recommendation": 'You can enable block public access settings only for access points, buckets and AWS accounts. Amazon S3 does not support block public access settings on a per-object basis. When you apply block public access settings to an account, the settings apply to all AWS Regions globally. The settings might not take effect in all Regions immediately or simultaneously, but they eventually propagate to all Regions.'
    },
    's3_bucket_secure_transport_policy': {
        "title": 'Check if S3 buckets have secure transport policy.',
        "severity": 'Medium',
        "description": 'Check if S3 buckets have secure transport policy.',
        "service": 's3',
        "recommendation": 'Ensure that S3 buckets have encryption in transit enabled.'
    },
    's3_bucket_server_access_logging_enabled': {
        "title": 'Check if S3 buckets have server access logging enabled',
        "severity": 'Medium',
        "description": 'Check if S3 buckets have server access logging enabled',
        "service": 's3',
        "recommendation": 'Ensure that S3 buckets have Logging enabled. CloudTrail data events can be used in place of S3 bucket logging. If that is the case, this finding can be considered a false positive.'
    },
    's3_bucket_shadow_resource_vulnerability': {
        "title": 'Check for S3 buckets vulnerable to Shadow Resource Hijacking (Bucket Monopoly)',
        "severity": 'High',
        "description": 'Checks for S3 buckets with predictable names that could be hijacked by an attacker before legitimate use, leading to data leakage or other security breaches.',
        "service": 's3',
        "recommendation": 'Ensure that all S3 buckets associated with your AWS account are owned by your account. Be cautious of services that create buckets with predictable names. Whenever possible, pre-create these buckets in all regions to prevent hijacking.'
    },
    's3_multi_region_access_point_public_access_block': {
        "title": 'Block Public Access Settings enabled on Multi Region Access Points.',
        "severity": 'High',
        "description": 'Ensures that public access is blocked on S3 Access Points.',
        "service": 's3',
        "recommendation": 'Ensure S3 multi region access points are private by default, applying strict access controls, and regularly auditing permissions to prevent unauthorized public access.'
    },
    'sagemaker_endpoint_config_prod_variant_instances': {
        "title": 'SageMaker endpoint production variants should have at least two initial instances',
        "severity": 'Medium',
        "description": 'This control checks whether production variants of an Amazon SageMaker endpoint have an initial instance count greater than 1. A single instance creates a single point of failure and reduces availability.',
        "service": 'sagemaker',
        "recommendation": 'To increase the initial instance count, configure your SageMaker endpoint to use more than 1 instance in the production variant for high availability.'
    },
    'sagemaker_models_network_isolation_enabled': {
        "title": 'Check if Amazon SageMaker Models have network isolation enabled',
        "severity": 'Medium',
        "description": 'Check if Amazon SageMaker Models have network isolation enabled',
        "service": 'sagemaker',
        "recommendation": 'Restrict which traffic can access by launching Studio in a Virtual Private Cloud (VPC) of your choosing.'
    },
    'sagemaker_models_vpc_settings_configured': {
        "title": 'Check if Amazon SageMaker Models have VPC settings configured',
        "severity": 'Medium',
        "description": 'Check if Amazon SageMaker Models have VPC settings configured',
        "service": 'sagemaker',
        "recommendation": 'Restrict which traffic can access by launching Studio in a Virtual Private Cloud (VPC) of your choosing.'
    },
    'sagemaker_notebook_instance_encryption_enabled': {
        "title": 'Check if Amazon SageMaker Notebook instances have data encryption enabled',
        "severity": 'Medium',
        "description": 'Check if Amazon SageMaker Notebook instances have data encryption enabled',
        "service": 'sagemaker',
        "recommendation": 'Specify AWS KMS keys to use for input and output from S3 and EBS.'
    },
    'sagemaker_notebook_instance_root_access_disabled': {
        "title": 'Check if Amazon SageMaker Notebook instances have root access disabled',
        "severity": 'Medium',
        "description": 'Check if Amazon SageMaker Notebook instances have root access disabled',
        "service": 'sagemaker',
        "recommendation": 'Set the RootAccess field to Disabled. You can also disable root access for users when you create or update a notebook instance in the Amazon SageMaker console.'
    },
    'sagemaker_notebook_instance_vpc_settings_configured': {
        "title": 'Check if Amazon SageMaker Notebook instances have VPC settings configured',
        "severity": 'Medium',
        "description": 'Check if Amazon SageMaker Notebook instances have VPC settings configured',
        "service": 'sagemaker',
        "recommendation": 'Restrict which traffic can access by launching Studio in a Virtual Private Cloud (VPC) of your choosing..'
    },
    'sagemaker_notebook_instance_without_direct_internet_access_configured': {
        "title": 'Check if Amazon SageMaker Notebook instances have direct internet access',
        "severity": 'Medium',
        "description": 'Check if Amazon SageMaker Notebook instances have direct internet access',
        "service": 'sagemaker',
        "recommendation": 'Restrict which traffic can access by launching Studio in a Virtual Private Cloud (VPC) of your choosing.'
    },
    'sagemaker_training_jobs_intercontainer_encryption_enabled': {
        "title": 'Check if Amazon SageMaker Training jobs have intercontainer encryption enabled',
        "severity": 'Medium',
        "description": 'Check if Amazon SageMaker Training jobs have intercontainer encryption enabled',
        "service": 'sagemaker',
        "recommendation": 'Internetwork communications support TLS 1.2 encryption between all components and clients.'
    },
    'sagemaker_training_jobs_network_isolation_enabled': {
        "title": 'Check if Amazon SageMaker Training jobs have network isolation enabled',
        "severity": 'Medium',
        "description": 'Check if Amazon SageMaker Training jobs have network isolation enabled',
        "service": 'sagemaker',
        "recommendation": 'Restrict which traffic can access by launching Studio in a Virtual Private Cloud (VPC) of your choosing.'
    },
    'sagemaker_training_jobs_volume_and_output_encryption_enabled': {
        "title": 'Check if Amazon SageMaker Training jobs have volume and output with KMS encryption enabled',
        "severity": 'Medium',
        "description": 'Check if Amazon SageMaker Training jobs have volume and output with KMS encryption enabled',
        "service": 'sagemaker',
        "recommendation": 'Specify AWS KMS keys to use for input and output from S3 and EBS.'
    },
    'sagemaker_training_jobs_vpc_settings_configured': {
        "title": 'Check if Amazon SageMaker Training job have VPC settings configured.',
        "severity": 'Medium',
        "description": 'Check if Amazon SageMaker Training job have VPC settings configured.',
        "service": 'sagemaker',
        "recommendation": 'Restrict which traffic can access by launching Studio in a Virtual Private Cloud (VPC) of your choosing.'
    },
    'secretsmanager_automatic_rotation_enabled': {
        "title": 'Check if Secrets Manager secret rotation is enabled.',
        "severity": 'Medium',
        "description": 'Check if Secrets Manager secret rotation is enabled.',
        "service": 'secretsmanager',
        "recommendation": 'Implement automated detective control to scan accounts for passwords and secrets. Use secrets manager service to store and retrieve passwords and secrets.'
    },
    'secretsmanager_not_publicly_accessible': {
        "title": 'Ensure Secrets Manager secrets are not publicly accessible.',
        "severity": 'High',
        "description": 'This control checks whether Secrets Manager secrets are not publicly accessible via resource policies.',
        "service": 'secretsmanager',
        "recommendation": 'Review and remove any public access from Secrets Manager policies to follow the Principle of Least Privilege.'
    },
    'secretsmanager_secret_rotated_periodically': {
        "title": 'Secrets should be rotated periodically',
        "severity": 'Medium',
        "description": 'Secrets should be rotated periodically to reduce the risk of unauthorized access.',
        "service": 'secretsmanager',
        "recommendation": 'Configure automatic rotation for your Secrets Manager secrets.'
    },
    'secretsmanager_secret_unused': {
        "title": 'Ensure secrets manager secrets are not unused',
        "severity": 'Medium',
        "description": 'Checks whether Secrets Manager secrets are unused.',
        "service": 'secretsmanager',
        "recommendation": 'Regularly review Secrets Manager secrets and delete those that are no longer in use.'
    },
    'securityhub_enabled': {
        "title": 'Check if Security Hub is enabled and its standard subscriptions.',
        "severity": 'Medium',
        "description": 'Check if Security Hub is enabled and its standard subscriptions.',
        "service": 'securityhub',
        "recommendation": 'Security Hub is Regional. When you enable or disable a security standard, it is enabled or disabled only in the current Region or in the Region that you specify.'
    },
    'servicecatalog_portfolio_shared_within_organization_only': {
        "title": 'Service Catalog portfolio is shared only within the AWS Organization',
        "severity": 'High',
        "description": '**AWS Service Catalog portfolios** are assessed to confirm sharing occurs via **AWS Organizations** integration, not direct `ACCOUNT` shares. It reviews shared portfolios and identifies those targeted to individual accounts instead of organizational scopes.',
        "service": 'servicecatalog',
        "recommendation": 'Prefer **organizational sharing** for portfolios and avoid `ACCOUNT` targets. Enforce **least privilege** on portfolio access and launch roles, and review shares regularly. Apply **separation of duties** and **defense in depth** so only governed accounts consume products and blast radius remains constrained.'
    },
    'ses_identity_not_publicly_accessible': {
        "title": 'Ensure that SES identities are not publicly accessible',
        "severity": 'High',
        "description": 'This control checks whether SES identities are not publicly accessible via resource policies.',
        "service": 'ses',
        "recommendation": 'Review and restrict SES identity policies to prevent public access. Ensure policies follow the Principle of Least Privilege.'
    },
    'shield_advanced_protection_in_associated_elastic_ips': {
        "title": 'Check if Elastic IP addresses with associations are protected by AWS Shield Advanced.',
        "severity": 'Medium',
        "description": 'Check if Elastic IP addresses with associations are protected by AWS Shield Advanced.',
        "service": 'shield',
        "recommendation": 'Add as a protected resource in AWS Shield Advanced.'
    },
    'shield_advanced_protection_in_classic_load_balancers': {
        "title": 'Check if Classic Load Balancers are protected by AWS Shield Advanced.',
        "severity": 'Medium',
        "description": 'Check if Classic Load Balancers are protected by AWS Shield Advanced.',
        "service": 'shield',
        "recommendation": 'Add as a protected resource in AWS Shield Advanced.'
    },
    'shield_advanced_protection_in_cloudfront_distributions': {
        "title": 'Check if Cloudfront distributions are protected by AWS Shield Advanced.',
        "severity": 'Medium',
        "description": 'Check if Cloudfront distributions are protected by AWS Shield Advanced.',
        "service": 'shield',
        "recommendation": 'Add as a protected resource in AWS Shield Advanced.'
    },
    'shield_advanced_protection_in_global_accelerators': {
        "title": 'Check if Global Accelerators are protected by AWS Shield Advanced.',
        "severity": 'Medium',
        "description": 'Check if Global Accelerators are protected by AWS Shield Advanced.',
        "service": 'shield',
        "recommendation": 'Add as a protected resource in AWS Shield Advanced.'
    },
    'shield_advanced_protection_in_internet_facing_load_balancers': {
        "title": 'Check if internet-facing Application Load Balancers are protected by AWS Shield Advanced.',
        "severity": 'Medium',
        "description": 'Check if internet-facing Application Load Balancers are protected by AWS Shield Advanced.',
        "service": 'shield',
        "recommendation": 'Add as a protected resource in AWS Shield Advanced.'
    },
    'shield_advanced_protection_in_route53_hosted_zones': {
        "title": 'Check if Route53 hosted zones are protected by AWS Shield Advanced.',
        "severity": 'Medium',
        "description": 'Check if Route53 hosted zones are protected by AWS Shield Advanced.',
        "service": 'shield',
        "recommendation": 'Add as a protected resource in AWS Shield Advanced.'
    },
    'sns_subscription_not_using_http_endpoints': {
        "title": 'SNS subscription uses an HTTPS endpoint',
        "severity": 'High',
        "description": 'Amazon SNS subscriptions are evaluated for endpoint protocol. Subscriptions using `http` are identified, while **HTTPS** endpoints indicate encrypted delivery in transit.',
        "service": 'sns',
        "recommendation": 'Require **HTTPS** for all SNS subscription endpoints. Prefer domain-based endpoints, verify SNS message signatures, and apply **least privilege**. Enforce TLS using IAM conditions like `aws:SecureTransport`, and use private connectivity (VPC endpoints) where possible for defense in depth.'
    },
    'sns_topics_kms_encryption_at_rest_enabled': {
        "title": 'SNS topic is encrypted at rest with KMS',
        "severity": 'High',
        "description": '**Amazon SNS topics** are assessed for **server-side encryption** with **AWS KMS**. Topics lacking a configured KMS key (e.g., missing `kms_master_key_id`) are identified as unencrypted at rest.',
        "service": 'sns',
        "recommendation": 'Enable **server-side encryption** on all SNS topics with **AWS KMS**; prefer **customer-managed keys** for control.\n\nApply **least privilege** on key use, enforce rotation, and monitor key/access logs. Minimize sensitive data in messages and use end-to-end encryption *where feasible* to add defense in depth.'
    },
    'sns_topics_not_publicly_accessible': {
        "title": 'SNS topic is not publicly accessible',
        "severity": 'High',
        "description": '**SNS topic policies** are analyzed for **public principals** (e.g., `*`). Topics that grant access without restrictive conditions such as `aws:SourceArn`, `aws:SourceAccount`, `aws:PrincipalOrgID`, or `sns:Endpoint` scoping are treated as publicly accessible.',
        "service": 'sns',
        "recommendation": 'Restrict the **topic policy** to specific principals and minimal actions:\n- Avoid `Principal:*`\n- Allow only needed actions (e.g., `sns:Publish`)\n- Add conditions like `aws:SourceArn`, `aws:SourceAccount`, `aws:PrincipalOrgID`, or `sns:Endpoint`\nApply **least privilege**, separate duties, and review policies regularly.'
    },
    'sqs_queues_not_publicly_accessible': {
        "title": 'Check if SQS queues have policy set as Public',
        "severity": 'Critical',
        "description": 'Check if SQS queues have policy set as Public',
        "service": 'sqs',
        "recommendation": 'Review service with overly permissive policies. Adhere to Principle of Least Privilege.'
    },
    'sqs_queues_server_side_encryption_enabled': {
        "title": 'Check if SQS queues have Server Side Encryption enabled',
        "severity": 'Medium',
        "description": 'Check if SQS queues have Server Side Encryption enabled',
        "service": 'sqs',
        "recommendation": 'Enable Encryption. Use a CMK where possible. It will provide additional management and privacy benefits'
    },
    'ssm_document_secrets': {
        "title": 'Find secrets in SSM Documents.',
        "severity": 'Critical',
        "description": 'Find secrets in SSM Documents.',
        "service": 'ssm',
        "recommendation": 'Implement automated detective control (e.g. using tools like Prowler) to scan accounts for passwords and secrets. Use Secrets Manager service to store and retrieve passwords and secrets.'
    },
    'ssm_documents_set_as_public': {
        "title": 'Check if there are SSM Documents set as public.',
        "severity": 'High',
        "description": 'Check if there are SSM Documents set as public.',
        "service": 'ssm',
        "recommendation": 'Carefully review the contents of the document before is shared. Enable SSM Block public sharing for documents.'
    },
    'ssm_managed_compliant_patching': {
        "title": 'Check if EC2 instances managed by Systems Manager are compliant with patching requirements.',
        "severity": 'High',
        "description": 'Check if EC2 instances managed by Systems Manager are compliant with patching requirements.',
        "service": 'ssm',
        "recommendation": 'Consider using SSM in all accounts and services to at least monitor for missing patches on servers. Use a robust process to apply security fixes as soon as they are made available. Patch compliance data from Patch Manager can be sent to AWS Security Hub to centralize security issues.'
    },
    'ssmincidents_enabled_with_plans': {
        "title": 'Ensure SSM Incidents is enabled with response plans.',
        "severity": 'Low',
        "description": 'Ensure SSM Incidents is enabled with response plans.',
        "service": 'ssmincidents',
        "recommendation": 'Enable SSM Incidents and create response plans'
    },
    'stepfunctions_statemachine_logging_enabled': {
        "title": 'Step Functions state machines should have logging enabled',
        "severity": 'Medium',
        "description": "This control checks if AWS Step Functions state machines have logging enabled. The control fails if the state machine doesn't have the loggingConfiguration property defined.",
        "service": 'stepfunctions',
        "recommendation": 'Configure logging for your Step Functions state machines to ensure that operational data is captured and available for debugging, monitoring, and auditing purposes.'
    },
    'storagegateway_fileshare_encryption_enabled': {
        "title": 'Check if AWS StorageGateway File Shares are encrypted with KMS CMK.',
        "severity": 'Low',
        "description": 'Ensure that Amazon Storage Gateway service is using AWS KMS Customer Master Keys (CMKs) instead of AWS managed-keys (i.e. default keys) for file share data encryption, in order to have a fine-grained control over data-at-rest encryption/decryption process and meet compliance requirements. An AWS Storage Gateway file share is a file system mount point backed by Amazon S3 cloud storage.',
        "service": 'storagegateway',
        "recommendation": 'Ensure that Amazon Storage Gateway service is using AWS KMS Customer Master Keys (CMKs).'
    },
    'storagegateway_gateway_fault_tolerant': {
        "title": 'Check if AWS StorageGateway Gateways are hosted in a fault-tolerant environment.',
        "severity": 'Low',
        "description": 'Storage Gateway, when hosted on an EC2 environment, runs on a single EC2 instance. This is a single-point of failure for any applications expecting highly available access to application storage.',
        "service": 'storagegateway',
        "recommendation": 'Migrating workloads to Amazon EFS, FSx, or other storage services can provide higher availability architectures if required.'
    },
    'transfer_server_in_transit_encryption_enabled': {
        "title": 'Transfer Family Servers should have encryption in transit enabled.',
        "severity": 'Medium',
        "description": 'Ensure that your Transfer Family servers have encryption in transit enabled.',
        "service": 'transfer',
        "recommendation": 'Configure AWS Transfer Family servers to use secure protocols, such as SFTP, FTPS, or AS2, instead of FTP to protect data in transit. These protocols offer encryption, reducing exposure to interception and manipulation attacks.'
    },
    'trustedadvisor_errors_and_warnings': {
        "title": 'Trusted Advisor check has no errors or warnings',
        "severity": 'Medium',
        "description": '**AWS Trusted Advisor** check statuses are assessed to identify items in `warning` or `error`. The finding reflects the state reported by Trusted Advisor across categories such as **Security**, **Fault Tolerance**, **Service Limits**, and **Cost**, indicating where configurations or quotas require attention.',
        "service": 'trustedadvisor',
        "recommendation": 'Adopt a continuous process to remediate Trusted Advisor findings:\n- Prioritize **`error`** then `warning`\n- Assign ownership and SLAs\n- Integrate alerts with workflows\n- Enforce **least privilege**, segmentation, encryption, MFA, and tested backups\n- Reassess regularly to confirm fixes and prevent regression'
    },
    'trustedadvisor_premium_support_plan_subscribed': {
        "title": 'AWS account is subscribed to an AWS Premium Support plan',
        "severity": 'Low',
        "description": '**AWS account** is subscribed to an **AWS Premium Support plan** (e.g., Business or Enterprise)',
        "service": 'trustedadvisor',
        "recommendation": 'Adopt **Business** or higher for production and mission-critical accounts.\n- Integrate Support into IR with defined contacts/severity\n- Enforce **least privilege** for case access\n- Use Trusted Advisor for proactive hardening\n- If opting out, ensure an equivalent 24/7 support and escalation path'
    },
    'vpc_different_regions': {
        "title": 'Ensure there are VPCs in more than one region',
        "severity": 'Medium',
        "description": 'Ensure there are VPCs in more than one region',
        "service": 'vpc',
        "recommendation": 'Ensure there are VPCs in more than one region'
    },
    'vpc_endpoint_connections_trust_boundaries': {
        "title": 'Find trust boundaries in VPC endpoint connections.',
        "severity": 'Medium',
        "description": 'Find trust boundaries in VPC endpoint connections.',
        "service": 'vpc',
        "recommendation": 'In multi Account environments identify untrusted links. Check trust chaining and dependencies between accounts.'
    },
    'vpc_endpoint_for_ec2_enabled': {
        "title": 'Amazon EC2 should be configured to use VPC endpoints that are created for the Amazon EC2 service.',
        "severity": 'Medium',
        "description": 'Ensure that a service endpoint for Amazon EC2 is created for each VPC. The check fails if a VPC does not have a VPC endpoint created for the Amazon EC2 service.',
        "service": 'vpc',
        "recommendation": 'To improve the security posture of your VPC, configure Amazon EC2 to use an interface VPC endpoint powered by AWS PrivateLink.'
    },
    'vpc_endpoint_multi_az_enabled': {
        "title": 'Amazon VPC Interface Endpoints should have ENIs in more than one subnet.',
        "severity": 'Medium',
        "description": 'Ensure that all vpc interface endpoints have ENIs in multiple subnets. If a VPC endpoint has an ENI in only a single subnet then this check will fail. You cannot create VPC Endpoints in 2 different subnets in the same AZ. So, for the purpose of VPC endpoints, having multiple subnets implies multiple AZs.',
        "service": 'vpc',
        "recommendation": 'To improve the availability of your services residing in your VPC, configure multiple subnets for VPC Interface Endpoints.'
    },
    'vpc_endpoint_services_allowed_principals_trust_boundaries': {
        "title": 'Find trust boundaries in VPC endpoint services allowlisted principles.',
        "severity": 'Medium',
        "description": 'Find trust boundaries in VPC endpoint services allowlisted principles.',
        "service": 'vpc',
        "recommendation": 'In multi Account environments identify untrusted links. Check trust chaining and dependencies between accounts.'
    },
    'vpc_flow_logs_enabled': {
        "title": 'Ensure VPC Flow Logging is Enabled in all VPCs.',
        "severity": 'Medium',
        "description": 'Ensure VPC Flow Logging is Enabled in all VPCs.',
        "service": 'vpc',
        "recommendation": 'It is recommended that VPC Flow Logs be enabled for packet Rejects for VPCs.'
    },
    'vpc_peering_routing_tables_with_least_privilege': {
        "title": 'Ensure routing tables for VPC peering are least access.',
        "severity": 'Medium',
        "description": 'Ensure routing tables for VPC peering are least access.',
        "service": 'vpc',
        "recommendation": 'Review routing tables of peered VPCs for whether they route all subnets of each VPC and whether that is necessary to accomplish the intended purposes for peering the VPCs.'
    },
    'vpc_subnet_different_az': {
        "title": 'Ensure all VPC has subnets in more than one availability zone',
        "severity": 'Medium',
        "description": 'Ensure all VPC has subnets in more than one availability zone',
        "service": 'vpc',
        "recommendation": 'Ensure all VPC has subnets in more than one availability zone'
    },
    'vpc_subnet_no_public_ip_by_default': {
        "title": 'Ensure VPC subnets do not assign public IP by default',
        "severity": 'Medium',
        "description": 'Ensure VPC subnets do not assign public IP by default',
        "service": 'vpc',
        "recommendation": 'VPC subnets should not allow automatic public IP assignment'
    },
    'vpc_subnet_separate_private_public': {
        "title": 'Ensure all VPC has public and private subnets defined',
        "severity": 'Medium',
        "description": 'Ensure all VPC has public and private subnets defined',
        "service": 'vpc',
        "recommendation": 'Ensure all VPC has public and private subnets defined'
    },
    'vpc_vpn_connection_tunnels_up': {
        "title": 'Both VPN tunnels for an AWS Site-to-Site VPN connection should be up',
        "severity": 'Medium',
        "description": 'A VPN tunnel is an encrypted link where data can pass from the customer network to or from AWS within an AWS Site-to-Site VPN connection. Each VPN connection includes two VPN tunnels which you can simultaneously use for high availability. Ensuring that both VPN tunnels are up for a VPN connection is important for confirming a secure and highly available connection between an AWS VPC and your remote network.',
        "service": 'vpc',
        "recommendation": 'To modify VPN tunnel options, see Modifying Site-to-Site VPN tunnel options in the AWS Site-to-Site VPN User Guide.'
    },
    'waf_global_rule_with_conditions': {
        "title": 'AWS WAF Classic Global rule has at least one condition',
        "severity": 'Medium',
        "description": '**AWS WAF Classic global rules** contain at least one **condition** that matches HTTP(S) requests the rule evaluates for action (e.g., `allow`, `block`, `count`).',
        "service": 'waf',
        "recommendation": 'Attach at least one precise **condition** to every rule, aligned to known threats and application context. Apply **least privilege** for traffic, use managed rule groups for **defense in depth**, and routinely review rules to remove placeholders. *If on Classic*, plan migration to WAFv2.'
    },
    'waf_global_rulegroup_not_empty': {
        "title": 'AWS WAF Classic global rule group has at least one rule',
        "severity": 'High',
        "description": '**AWS WAF Classic global rule groups** are assessed for the presence of **one or more rules**. Empty groups are identified even when referenced by a web ACL, meaning the group adds no match logic.',
        "service": 'waf',
        "recommendation": 'Populate each rule group with **effective rules** aligned to application threats; choose `block` or `count` actions as appropriate. Prefer **managed rule groups** as a baseline and layer custom rules for **least privilege**. Avoid placeholder groups, test in staging, and monitor metrics to tune.'
    },
    'waf_global_webacl_logging_enabled': {
        "title": 'AWS WAF Classic Global Web ACL has logging enabled',
        "severity": 'Medium',
        "description": '**AWS WAF Classic global Web ACLs** have **logging** enabled to capture evaluated web requests and rule actions for each ACL',
        "service": 'waf',
        "recommendation": 'Enable **logging** on all global Web ACLs and send records to a centralized logging platform. Apply **least privilege** to log destinations and redact sensitive fields. Monitor and alert on anomalies, and integrate logs with incident response for **defense in depth** and faster containment.'
    },
    'waf_global_webacl_with_rules': {
        "title": 'AWS WAF Classic global Web ACL has at least one rule or rule group',
        "severity": 'Medium',
        "description": '**AWS WAF Classic global web ACLs** are evaluated for the presence of at least one **rule** or **rule group** that inspects HTTP(S) requests',
        "service": 'waf',
        "recommendation": 'Populate each global web ACL with effective protections:\n- Use rule groups and targeted rules (managed, rate-based, IP sets)\n- Apply least privilege: default `block` where feasible; explicitly `allow` required traffic\n- Layer defenses and enable logging to tune policies\n- *Consider migrating to WAFv2*'
    },
    'waf_regional_rule_with_conditions': {
        "title": 'AWS WAF Classic Regional rule has at least one condition',
        "severity": 'Medium',
        "description": '**AWS WAF Classic Regional rules** have one or more **conditions (predicates)** attached (IP, byte/regex, geo, size, SQLi/XSS) to define which requests the rule evaluates',
        "service": 'waf',
        "recommendation": 'Define precise **conditions** for each rule (e.g., IP, pattern, geo, size) and avoid placeholder rules. Apply **least privilege** filtering, review rule order, and use layered controls for **defense in depth**. Regularly validate and monitor rule effectiveness.'
    },
    'waf_regional_rulegroup_not_empty': {
        "title": 'AWS WAF Classic Regional rule group has at least one rule',
        "severity": 'Medium',
        "description": '**AWS WAF Classic Regional rule groups** are evaluated to confirm they contain at least one **rule**. Groups with no rule entries are considered empty.',
        "service": 'waf',
        "recommendation": 'Apply **least privilege**: populate each rule group with vetted rules aligned to your threat model, using `ALLOW`, `BLOCK`, or `COUNT` actions as appropriate. Remove or disable unused groups to avoid false assurance. Validate behavior in staging and monitor metrics to maintain **defense in depth**.'
    },
    'waf_regional_webacl_with_rules': {
        "title": 'AWS WAF Classic Regional Web ACL has at least one rule or rule group',
        "severity": 'Medium',
        "description": '**AWS WAF Classic Regional web ACL** contains at least one **rule** or **rule group** to inspect and act on HTTP(S) requests. An ACL with no entries is considered empty.',
        "service": 'waf',
        "recommendation": 'Populate each web ACL with at least one **rule** or **rule group** that inspects requests and enforces **least privilege**. Apply defense in depth by combining managed and custom rules, include rate controls where appropriate, and review regularly. *Default to blocking undesired traffic; only permit required patterns*.'
    },
    'wafv2_webacl_logging_enabled': {
        "title": 'AWS WAFv2 Web ACL has logging enabled',
        "severity": 'Medium',
        "description": '**AWS WAFv2 Web ACLs** with **logging** capture details of inspected requests and rule evaluations. The assessment determines for each Web ACL whether logging is configured to record traffic analyzed by that ACL.',
        "service": 'wafv2',
        "recommendation": 'Enable **logging** on all WAFv2 Web ACLs to a centralized destination. Apply **least privilege** for log delivery, **redact sensitive fields**, and filter to retain high-value events. Integrate with monitoring/SIEM for **alerting and correlation**, and review routinely as part of **defense in depth**.'
    },
    'wafv2_webacl_rule_logging_enabled': {
        "title": 'AWS WAFv2 Web ACL has Amazon CloudWatch metrics enabled for all rules and rule groups',
        "severity": 'Medium',
        "description": '**AWS WAFv2 Web ACLs** are assessed to confirm that every associated **rule** and **rule group** has **CloudWatch metrics** enabled for visibility into rule evaluations and traffic',
        "service": 'wafv2',
        "recommendation": 'Enable **CloudWatch metrics** for all WAF rules and rule groups (*including managed rule groups*). Use consistent metric names, centralize dashboards and alerts, and review trends to validate rule efficacy. Integrate with a SIEM for **defense in depth** and tune rules based on telemetry.'
    },
    'wafv2_webacl_with_rules': {
        "title": 'AWS WAFv2 Web ACL has at least one rule or rule group attached',
        "severity": 'High',
        "description": '**AWS WAFv2 web ACLs** are evaluated for the presence of at least one configured **rule** or **rule group** that defines how HTTP(S) requests are inspected and acted upon.',
        "service": 'wafv2',
        "recommendation": 'Populate each web ACL with targeted rules or managed rule groups to enforce least-privilege web access: cover common exploits (SQLi/XSS), IP reputation, and rate limits, scoped to your apps. Use a conservative `DefaultAction`, monitor metrics/logs, and continually tune-supporting **defense in depth** and **zero trust**.'
    },
    'wellarchitected_workload_no_high_or_medium_risks': {
        "title": 'Check for medium and high risks identified in workloads defined in the AWS Well-Architected Tool.',
        "severity": 'Medium',
        "description": 'The Well-Architected Tool uses the AWS Well-Architected Framework to compare your cloud workloads against best practices across five architectural pillars: security, reliability, performance efficiency, operational excellence, and cost optimization',
        "service": 'wellarchitected',
        "recommendation": 'With the AWS Well-Architected Tool tool, you can analyze your workloads using a consistent process, pinpoint any medium or high-risk issues, and identify the next steps that must be taken for improvement'
    },
    'workspaces_volume_encryption_enabled': {
        "title": 'Ensure that your Amazon WorkSpaces storage volumes are encrypted in order to meet security and compliance requirements',
        "severity": 'High',
        "description": 'Ensure that your Amazon WorkSpaces storage volumes are encrypted in order to meet security and compliance requirements',
        "service": 'workspaces',
        "recommendation": 'WorkSpaces is integrated with the AWS Key Management Service (AWS KMS). This enables you to encrypt storage volumes of WorkSpaces using AWS KMS Key. When you launch a WorkSpace you can encrypt the root volume (for Microsoft Windows - the C drive, for Linux - /) and the user volume (for Windows - the D drive, for Linux - /home). Doing so ensures that the data stored at rest - disk I/O to the volume - and snapshots created from the volumes are all encrypted'
    },
    'workspaces_vpc_2private_1public_subnets_nat': {
        "title": 'Ensure that the Workspaces VPC are deployed following the best practices using 1 public subnet and 2 private subnets with a NAT Gateway attached',
        "severity": 'Medium',
        "description": 'Ensure that the Workspaces VPC are deployed following the best practices using 1 public subnet and 2 private subnets with a NAT Gateway attached',
        "service": 'workspaces',
        "recommendation": 'Follow the documentation and deploy Workspaces VPC using 1 public subnet and 2 private subnets with a NAT Gateway attached'
    },
}
