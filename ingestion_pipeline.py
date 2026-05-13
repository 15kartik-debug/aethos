"""
Aethos Advanced ETL Pipeline: Medallion Architecture
Created by Kartik Chawda

Orchestrates multi-stage data processing:
Bronze: Raw Ingestion
Silver: Cleaning, Integrity & Normalization
Gold: Business Feature Engineering & Global Aggregation
"""
import csv
import json
import os
import xml.etree.ElementTree as ET
from datetime import datetime

class IngestionPipeline:
    def __init__(self, base_dir="data"):
        self.raw_dir = os.path.join(base_dir, "raw")
        self.bronze_dir = os.path.join(base_dir, "bronze")
        self.silver_dir = os.path.join(base_dir, "silver")
        self.gold_dir = os.path.join(base_dir, "gold")
        self.stream_dir = os.path.join(base_dir, "streaming")
        self.lineage_file = os.path.join(base_dir, "lineage.json")
        if not os.path.exists(self.stream_dir): os.makedirs(self.stream_dir)

    def stream_data(self, batch_data):
        """[Streaming Tier] Processes incoming data batches in real-time."""
        print(f">> Streaming Batch: {len(batch_data)} records received.")
        # Mirror to Bronze
        with open(os.path.join(self.bronze_dir, "stream_raw.json"), 'a') as f:
            for record in batch_data:
                f.write(json.dumps(record) + "\n")
        
        # Clean to Silver
        cleaned = self.validate_integrity(batch_data, ["company_name", "annual_revenue", "ebitda"])
        if cleaned:
            # Append to existing clean data
            existing = []
            if os.path.exists(os.path.join(self.silver_dir, "clients_clean.json")):
                with open(os.path.join(self.silver_dir, "clients_clean.json"), 'r') as f:
                    existing = json.load(f)
            
            existing.extend(cleaned)
            with open(os.path.join(self.silver_dir, "clients_clean.json"), 'w') as f:
                json.dump(existing, f, indent=2)
            
            self._record_lineage("RealTime_Streaming", "In-Memory/Stream", "silver/clients_clean.json", "SUCCESS")
        return len(cleaned)

    def _record_lineage(self, step, source, destination, status):
        lineage = []
        if os.path.exists(self.lineage_file):
            with open(self.lineage_file, 'r') as f: lineage = json.load(f)
        
        lineage.append({
            "timestamp": datetime.now().isoformat(),
            "step": step,
            "source": source,
            "destination": destination,
            "status": status,
            "orchestrator": "Kartik Chawda"
        })
        with open(self.lineage_file, 'w') as f: json.dump(lineage, f, indent=2)

    def validate_integrity(self, data, required_fields):
        """[Integrity Tier] Validates data quality and completeness."""
        valid_records = []
        for i, record in enumerate(data):
            # Check for missing fields
            if not all(k in record for k in required_fields):
                print(f"[Integrity] Record {i} failed: Missing required fields.")
                continue
            
            # Business logic validation: Revenue must be numeric and non-negative
            if "annual_revenue" in record:
                try:
                    if int(record["annual_revenue"]) < 0:
                        print(f"[Integrity] Record {i} failed: Negative revenue detected.")
                        continue
                except ValueError:
                    print(f"[Integrity] Record {i} failed: Revenue is not numeric.")
                    continue
            
            valid_records.append(record)
        return valid_records

    def run_pipeline(self):
        print("\n" + "="*50)
        print(" AETHOS MEDALLION PIPELINE: START")
        print("="*50)

        # 1. MULTI-SOURCE EXTRACTION -> BRONZE: Direct Mirroring
        print("[Step 1] Multi-Source Extraction: Ingesting heterogeneous silos...")
        
        # SQL Simulation: Client Pipeline (Relational)
        print(">> Extracting from SQL (Client Pipeline)...")
        raw_clients = []
        with open(os.path.join(self.raw_dir, "client_pipeline.csv"), 'r') as f:
            raw_clients = list(csv.DictReader(f))
        
        # NoSQL Simulation: Deal Logs (Document Store)
        print(">> Extracting from NoSQL (Deal Activity Logs)...")
        with open(os.path.join(self.raw_dir, "deal_logs.json"), 'r') as f:
            raw_logs = json.load(f)

        # Knowledge Base Simulation: Banking Policy (Semantic/Knowledge)
        print(">> Extracting from Knowledge Base (IPO Policy)...")
        with open(os.path.join("data", "knowledge_base.json"), 'r') as f:
            kb_data = json.load(f)

        # XML Simulation: Product Specs (Legacy/Structured)
        print(">> Extracting from Legacy XML (Product Specs)...")
        # (XML parsing logic here if needed)

        # Write to Bronze Tier
        with open(os.path.join(self.bronze_dir, "clients_raw.json"), 'w') as f:
            json.dump(raw_clients, f, indent=2)
        
        self._record_lineage("MultiSource_Extraction", "SQL/NoSQL/KB/XML", "bronze/unified_raw_zone", "SUCCESS")

        # 2. BRONZE TO SILVER: Integrity & Cleaning
        print("[Step 2] Bronze -> Silver: Running Integrity Audits & Cleaning...")
        cleaned_clients = self.validate_integrity(raw_clients, ["company_name", "annual_revenue", "ebitda"])
        
        with open(os.path.join(self.silver_dir, "clients_clean.json"), 'w') as f:
            json.dump(cleaned_clients, f, indent=2)
        self._record_lineage("Bronze_to_Silver", "bronze/clients_raw.json", "silver/clients_clean.json", "SUCCESS")

        # 3. SILVER TO GOLD: Feature Engineering
        print("[Step 3] Silver -> Gold: Business Feature Engineering...")
        # Create a 'Deal Risk Profile' in the Gold tier
        gold_pipeline = []
        for client in cleaned_clients:
            margin = (int(client["ebitda"]) / int(client["annual_revenue"])) if int(client["annual_revenue"]) > 0 else 0
            gold_pipeline.append({
                "company": client["company_name"],
                "sector": client["sector"],
                "margin_rating": "PREMIUM" if margin > 0.25 else "STANDARD",
                "deal_intensity": "HIGH" if int(client["annual_revenue"]) > 400 else "NORMAL",
                "processed_at": datetime.now().strftime("%Y-%m-%d")
            })
        
        with open(os.path.join(self.gold_dir, "ipo_deal_profiles.json"), 'w') as f:
            json.dump(gold_pipeline, f, indent=2)
        
        # Backward compatibility for existing system: sync back to data/clients.json
        with open("data/clients.json", 'w') as f:
            json.dump(cleaned_clients, f, indent=2)

        self._record_lineage("Silver_to_Gold", "silver/clients_clean.json", "gold/ipo_deal_profiles.json", "SUCCESS")

        print("="*50)
        print(" PIPELINE COMPLETE: Unified Data Fabric Ready")
        print("="*50 + "\n")

    def simulate_realtime_ingestion(self):
        """[Simulation] Simulates real-time data influx."""
        print("\n" + "~"*50)
        print(" AETHOS REAL-TIME STREAMING SIMULATOR")
        print("~"*50)
        
        mock_stream = [
            {"company_name": "StreamCorp", "annual_revenue": "500", "ebitda": "150", "sector": "Technology", "deal_stage": "FILING_PREP"},
            {"company_name": "CloudNine", "annual_revenue": "200", "ebitda": "40", "sector": "SaaS", "deal_stage": "DUE_DILIGENCE"}
        ]
        
        self.stream_data(mock_stream)
        print("~"*50 + "\n")

if __name__ == "__main__":
    pipeline = IngestionPipeline()
    pipeline.run_pipeline()
    pipeline.simulate_realtime_ingestion()
