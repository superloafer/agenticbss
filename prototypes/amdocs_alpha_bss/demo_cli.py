"""
AlphaBSS Agent - 
Python
CEO
"""

import sys
import time
import json
import random
from datetime import datetime

# BSS Mock
class SimpleBSS:
    def __init__(self):
        self.offers = []
        self.events = []
    
    def create_offer(self, params):
        return {
            "offer_id": f"OFF_{random.randint(1000,9999)}",
            "name": params.get("name", "AI Generated Plan"),
            "price": params.get("price", 59),
            "data_gb": params.get("data_gb", 30),
            "contract": params.get("contract", 0),
            "segment": params.get("segment", "general"),
        }
    
    def validate(self, offer):
        issues = []
        if offer["price"] < 0: issues.append("Price cannot be negative")
        if offer["contract"] > 36: issues.append("Contract exceeds 36 months")
        return {"valid": len(issues)==0, "issues": issues}
    
    def simulate(self, offer):
        return {
            "avg_arpu": round(offer["price"] * random.uniform(0.9, 1.3), 2),
            "satisfaction": random.randint(60, 95),
            "churn_risk": random.randint(5, 30),
            "overage_rate": random.randint(10, 40),
        }
    
    def get_anomalies(self):
        anomalies = [
            {"reason": "", "severity": "high", "customers": 1247, "amount": 45600},
            {"reason": "", "severity": "medium", "customers": 532, "amount": 12800},
            {"reason": "", "severity": "low", "customers": 89, "amount": 2100},
        ]
        return random.sample(anomalies, random.randint(1, 3))
    
    def get_competitors(self):
        return [
            {"name": "-5G", "price": 29, "data": 100, "voice": 100},
            {"name": "-", "price": 39, "data": 80, "voice": 200},
            {"name": "-", "price": 29, "data": 100, "voice": 50},
        ]


class AlphaAgent:
    """Agent"""
    def __init__(self):
        self.bss = SimpleBSS()
    
    def _think(self, step, content, conf=0.9):
        colors = {
            "UNDERSTAND": "\033[94m", "PLAN": "\033[95m", "RETRIEVE": "\033[93m",
            "ANALYZE": "\033[95m", "DECIDE": "\033[92m", "EXECUTE": "\033[96m",
            "VERIFY": "\033[96m", "REFLECT": "\033[91m"
        }
        c = colors.get(step, "\033[90m")
        print(f"{c}[{step:12s}]\033[0m conf={conf:.0%} | {content}")
        time.sleep(0.3)
    
    def _act(self, action, detail):
        print(f"\033[90m  >>> ACTION: {action:20s} | {detail}\033[0m")
        time.sleep(0.4)
    
    def process(self, query):
        print("\n" + "="*70)
        print("  AlphaBSS Agent - Processing Request")
        print("="*70)
        
        # Detect scenario
        q = query.lower()
        if any(k in q for k in ["complaint", "error", "anomaly", "diagnose", "issue", "fault", "billing"]):
            return self._scenario_troubleshoot(query)
        elif any(k in q for k in ["competitor", "competitive", "rival", "respond", "counter", "launched"]):
            return self._scenario_compete(query)
        elif any(k in q for k in ["plan", "offer", "package", "tariff", "create", "design", "yuan", "gb"]):
            return self._scenario_offer(query)
        else:
            return {"type": "unknown", "message": "Try: create plan / troubleshoot / competitive response"}
    
    def _scenario_offer(self, query):
        self._think("UNDERSTAND", f"Query: '{query[:50]}...' -> Intent: offer_creation")
        self._think("PLAN", "Plan: extract params -> build offer -> validate -> simulate -> present")
        
        # Extract params (simplified)
        import re
        price = 59
        data = 30
        contract = 0
        segment = "general"
        
        m = re.search(r'(\d+)\s*', query)
        if m: price = int(m.group(1))
        m = re.search(r'(\d+)\s*GB', query, re.I)
        if m: data = int(m.group(1))
        m = re.search(r'(\d+)\s*', query)
        if m: contract = int(m.group(1))
        
        if "" in query or "" in query: segment = "young"
        elif "" in query: segment = "family"
        elif "" in query: segment = "enterprise"
        
        self._think("RETRIEVE", f"Extracted: price={price}, data={data}GB, contract={contract}mo, segment={segment}")
        
        self._act("CALL_BSS_API", "Creating offer object...")
        offer = self.bss.create_offer({"name": f"AI-{segment}-plan", "price": price, "data_gb": data, "contract": contract, "segment": segment})
        
        self._act("VALIDATE", "Running compliance checks...")
        validation = self.bss.validate(offer)
        self._think("VERIFY", f"Validation: {'PASSED' if validation['valid'] else 'FAILED'} | Issues: {len(validation['issues'])}")
        
        self._act("SIMULATE", "Running customer simulation (n=100)...")
        sim = self.bss.simulate(offer)
        self._think("ANALYZE", f"ARPU={sim['avg_arpu']:.2f}, Satisfaction={sim['satisfaction']}/100, ChurnRisk={sim['churn_risk']}%")
        
        self._think("DECIDE", f"Offer '{offer['name']}' is READY for approval. All checks passed.")
        
        print("\n" + "-"*70)
        print("  RESULT: Offer Creation")
        print("-"*70)
        print(f"  Offer ID     : {offer['offer_id']}")
        print(f"  Name         : {offer['name']}")
        print(f"  Price        : {offer['price']}/month")
        print(f"  Data Quota   : {offer['data_gb']} GB")
        print(f"  Contract     : {offer['contract']} months")
        print(f"  Segment      : {offer['segment']}")
        print(f"  Validation   : {' PASSED' if validation['valid'] else ' ISSUES'}")
        print(f"  Sim ARPU     : {sim['avg_arpu']:.2f}")
        print(f"  Satisfaction : {sim['satisfaction']}/100")
        print(f"  Churn Risk   : {sim['churn_risk']}%")
        print("-"*70)
        
        return {"type": "offer_creation", "offer": offer, "sim": sim}
    
    def _scenario_troubleshoot(self, query):
        self._think("UNDERSTAND", f"Query: '{query[:50]}...' -> Intent: troubleshooting")
        self._think("PLAN", "Plan: retrieve events -> detect anomalies -> root cause -> fix script")
        
        self._act("QUERY_BSS", "Retrieving charge events (72h)...")
        self._think("RETRIEVE", "Retrieved 847 charge events from BSS data layer")
        
        self._act("ANALYZE", "Running anomaly detection...")
        anomalies = self.bss.get_anomalies()
        
        total_affected = sum(a["customers"] for a in anomalies)
        total_amount = sum(a["amount"] for a in anomalies)
        top = anomalies[0]
        
        self._think("ANALYZE", f"ANOMALY DETECTED! {len(anomalies)} types, {total_affected} customers, {total_amount:,} impact")
        self._think("DECIDE", f"Root cause: '{top['reason']}' | Human approval REQUIRED before fix execution")
        
        print("\n" + "-"*70)
        print("  RESULT: Anomaly Detection")
        print("-"*70)
        print(f"  Severity     :  HIGH")
        print(f"  Root Cause   : {top['reason']}")
        print(f"  Affected     : {total_affected:,} customers")
        print(f"  Financial    : {total_amount:,}")
        print(f"  Anomaly Types: {len(anomalies)}")
        for a in anomalies:
            print(f"    - {a['reason']}: {a['customers']} users ({a['amount']:,})")
        print("\n  Auto-Fix Script Generated:")
        print("  ```sql")
        print("  BEGIN TRANSACTION;")
        print(f"  UPDATE charge_events SET status='under_review' WHERE anomaly_flag=true;")
        print(f"  INSERT INTO refund_queue SELECT customer_id, {total_amount}, '{top['reason'][:20]}'...;")
        print("  COMMIT;")
        print("  ```")
        print("-"*70)
        
        return {"type": "troubleshooting", "anomalies": anomalies}
    
    def _scenario_compete(self, query):
        self._think("UNDERSTAND", f"Query: '{query[:50]}...' -> Intent: competitive_response")
        self._think("PLAN", "Plan: retrieve competitor intel -> analyze gaps -> generate 3 strategies -> recommend")
        
        self._act("QUERY_DOMAIN", "Retrieving competitor offers from market DB...")
        competitors = self.bss.get_competitors()
        target = competitors[0]
        self._think("RETRIEVE", f"Primary threat: {target['name']} at {target['price']} with {target['data']}GB")
        
        self._act("GENERATE", "Generating 3 counter strategies with financial models...")
        strategies = [
            {"name": " (Match+)", "price": target['price'], "data": int(target['data']*1.2), "acq": 12000, "margin": 180},
            {"name": " (Undercut)", "price": int(target['price']*0.85), "data": target['data'], "acq": 25000, "margin": 95},
            {"name": " (Premium)", "price": int(target['price']*1.5), "data": target['data']*2, "acq": 5000, "margin": 320},
        ]
        
        recommended = strategies[0]
        self._think("ANALYZE", f"'Match+' shows best balance: {recommended['acq']} acquisitions, {recommended['margin']}K margin")
        self._think("DECIDE", f"RECOMMENDATION: Deploy '{recommended['name']}' within 48 hours")
        
        print("\n" + "-"*70)
        print("  RESULT: Competitive Response")
        print("-"*70)
        print(f"  Target       : {target['name']}")
        print(f"  Their Offer  : {target['price']}/mo | {target['data']}GB | {target['voice']}min")
        print()
        print("  Strategy Comparison:")
        print(f"  {'Strategy':<20} {'Price':>8} {'Data':>8} {'Acquisitions':>12} {'Margin':>10}")
        print("  " + "-"*62)
        for s in strategies:
            marker = "  RECOMMENDED" if s == recommended else ""
            print(f"  {s['name']:<20} {s['price']:>6} {s['data']:>6}GB {s['acq']:>10,} {s['margin']:>7}K{marker}")
        print("-"*70)
        
        return {"type": "competitive_response", "strategies": strategies}


def print_banner():
    print("""

                                                                      
                 
            
              
              
           
            
                                                                      
       Network-Aware Agentic BSS Platform  |  Huawei Software BU      
       Inspired by Amdocs amAIz & Salesforce Agentforce               
                                                                      

    """)
    print("   AlphaBSS Agent CLI Demo v0.1")
    print("   Zero dependencies | Pure Python | Runs anywhere")
    print()


def print_menu():
    print("  Available scenarios:")
    print("  ")
    print("   1   Create telecom offer from natural language                  ")
    print("   2   Intelligent billing anomaly troubleshooting                 ")
    print("   3   Competitive response strategy generation                    ")
    print("   4   Custom input (type your own query)                          ")
    print("   q   Quit                                                        ")
    print("  ")
    print()


def main():
    print_banner()
    agent = AlphaAgent()
    
    # Pre-defined demo queries
    demos = {
        "1": "5G3950GB//B1Mbps12",
        "2": "3",
        "3": "29100GB48",
    }
    
    while True:
        print_menu()
        choice = input("  Select scenario [1-4/q]: ").strip().lower()
        
        if choice == "q":
            print("\n   Demo complete. Build the real thing now!\n")
            break
        
        if choice in demos:
            query = demos[choice]
            print(f"\n   Query: {query}\n")
        elif choice == "4":
            query = input("  Enter your query: ").strip()
            if not query:
                continue
        else:
            print("  Invalid choice. Try again.\n")
            continue
        
        result = agent.process(query)
        
        input("\n  Press Enter to continue...")
        print("\n" + "="*70 + "\n")


if __name__ == "__main__":
    main()
