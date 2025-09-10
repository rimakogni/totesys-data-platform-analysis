locals {
  db_credentials = jsondecode(data.aws_secretsmanager_secret_version.db.secret_string)
}

resource "aws_db_subnet_group" "warehouse_subnet_group" {
  name       = "data-warehouse-subnet-group"
  subnet_ids = aws_subnet.public_subnet[*].id

  tags = {
    Name = "data-warehouse-subnet-group"
  }
}

resource "aws_db_instance" "data_warehouse" {
  identifier             = "data-warehouse-db"
  engine                 = "postgres"
  engine_version         = "13.7" # Use latest stable version
  instance_class         = "db.t3.medium"
  allocated_storage      = 20
  max_allocated_storage  = 100
  storage_type           = "gp2"
  db_name                = var.db_name
  username               = local.db_credentials.username
  password               = local.db_credentials.password
  port                   = 5432
  
  # Use the secret from Secrets Manager for master password
  manage_master_user_password = false
  
  vpc_security_group_ids = [aws_security_group.db_sg.id]
  db_subnet_group_name   = aws_db_subnet_group.warehouse_subnet_group.name
  publicly_accessible    = true
  multi_az               = false
  backup_retention_period = 7
  skip_final_snapshot    = true
  deletion_protection    = false

  # Enable performance insights
  performance_insights_enabled = true

  tags = {
    Name = "data-warehouse-db"
  }
}