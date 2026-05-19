import argparse

from src.pipeline import Pipeline


def main():
    parser = argparse.ArgumentParser(description="MedCore Healthcare ETL Pipeline")
    parser.add_argument("--pipeline-config", default="config/pipeline.yaml")
    parser.add_argument("--schema-config", default="config/schema.yaml")
    args = parser.parse_args()
    Pipeline(args.pipeline_config, args.schema_config).run()


if __name__ == "__main__":
    main()
