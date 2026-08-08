# Terraform — AWS deployment

Provisions: ECR repo, ECS Fargate cluster + service, RDS Postgres (db.t3.micro), and a security group.
Deliberately uses your account's **default VPC** to keep this a learnable, low-cost portfolio deployment
rather than a full production VPC design (that's a good "what would you change for production" answer
to have ready in an interview: private subnets, an ALB in front of ECS, Secrets Manager instead of a
plain variable for db_password, etc.).

## Usage

```bash
terraform init
terraform plan -var="db_password=<choose-a-password>" -var="container_image=ghcr.io/<you>/netsentry-api:latest"
terraform apply -var="db_password=<choose-a-password>" -var="container_image=ghcr.io/<you>/netsentry-api:latest"
```

## Cost note

`db.t3.micro` + a single small Fargate task is inexpensive but **not free** — this will incur a small
AWS charge while running. Run `terraform destroy` when you're done demoing it, and take a screenshot
of it running first (a live URL + screenshot is worth more in an interview than a "trust me it worked").

## Not included (intentionally, to keep this buildable in a weekend)

- ALB / HTTPS — traffic hits the Fargate task's public IP directly on port 8000
- Redis/Celery worker as a second ECS service — for the demo, run the worker locally or via
  `docker-compose` pointed at the RDS endpoint
- Secrets Manager for the DB password — a `-var` is fine for a portfolio project, call this out
  as a known simplification if asked
