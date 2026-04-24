"""
Semantic Mapping Engine -- Auto-generates mappings between systems via Ontology
Inspired by Totogi's ontology-driven migration and adapter generation.
"""

import json
from typing import Dict, List, Any, Optional
from backend.ontology.model import OntologyRegistry, registry, CanonicalEntity, EntityType


class SemanticMapper:
    """Maps concepts between source and target systems using the ontology as a bridge."""

    def __init__(self, ontology: OntologyRegistry = None):
        self.ontology = ontology or registry

    def analyze_source(self, system: str, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze a source system schema and map to canonical types."""
        coverage = {"mapped": [], "unmapped": [], "coverage_percent": 0.0}
        total = len(schema)
        for field, field_type in schema.items():
            canonical = self.ontology.map_vendor_field(system, field)
            if canonical:
                coverage["mapped"].append({"field": field, "canonical": canonical, "type": field_type})
            else:
                coverage["unmapped"].append({"field": field, "type": field_type})
        coverage["coverage_percent"] = round(len(coverage["mapped"]) / total * 100, 1) if total > 0 else 0.0
        return coverage

    def generate_etl_mapping(self, source_system: str, target_system: str, source_schema: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate ETL field mappings from source -> ontology -> target."""
        mappings = []
        for field, field_type in source_schema.items():
            canonical = self.ontology.map_vendor_field(source_system, field)
            if canonical:
                # Find target field that maps back to same canonical
                target_field = self._find_target_field(target_system, canonical)
                mappings.append({
                    "source_field": field,
                    "source_type": field_type,
                    "canonical_type": canonical,
                    "target_field": target_field or "[MANUAL_MAP_REQUIRED]",
                    "transformation": self._suggest_transformation(field_type, target_field),
                    "auto_mapped": target_field is not None,
                })
            else:
                mappings.append({
                    "source_field": field,
                    "source_type": field_type,
                    "canonical_type": "UNKNOWN",
                    "target_field": "[MANUAL_MAP_REQUIRED]",
                    "transformation": "manual_review",
                    "auto_mapped": False,
                })
        return mappings

    def _find_target_field(self, target_system: str, canonical_type: str) -> Optional[str]:
        """Reverse lookup: find target field that maps to canonical type."""
        # In real implementation, this would query the ontology registry
        reverse_map = {
            "subscriber": ["customer_account", "contact", "user_profile", "sub"],
            "product": ["rate_plan", "quote_line_item", "product_spec", "plan"],
            "service": ["service_instance", "resource_allocation", "asset", "svc"],
            "charge": ["invoice_line", "bill_item"],
            "usage": ["usage_event"],
            "offer": ["opportunity"],
        }
        candidates = reverse_map.get(canonical_type, [])
        # Return first match in target system's known vocabulary
        for c in candidates:
            return c
        return None

    def _suggest_transformation(self, source_type: str, target_field: Optional[str]) -> str:
        """Suggest data transformation based on type compatibility."""
        if target_field is None:
            return "manual_review"
        type_map = {
            "string": "direct_copy",
            "integer": "cast_to_int",
            "float": "cast_to_decimal",
            "boolean": "cast_to_bool",
            "datetime": "format_iso8601",
            "json": "flatten_nested",
        }
        return type_map.get(source_type, "direct_copy")

    def generate_adapter_code(self, source_system: str, target_system: str, mappings: List[Dict[str, Any]]) -> str:
        """Generate Python adapter code for the mapping."""
        code_lines = [
            f"# Auto-generated adapter: {source_system} -> {target_system}",
            f"# Ontology-driven mapping with {len([m for m in mappings if m['auto_mapped']])}/{len(mappings)} auto-mapped fields",
            "",
            "def transform(record: dict) -> dict:",
            '    """Transform record from source to target canonical model."""',
            "    output = {}",
        ]
        for m in mappings:
            if m["auto_mapped"]:
                code_lines.append(f"    # {m['source_field']} -> {m['target_field']} ({m['canonical_type']})")
                if m["transformation"] == "direct_copy":
                    code_lines.append(f"    output['{m['target_field']}'] = record.get('{m['source_field']}')")
                elif m["transformation"] == "cast_to_int":
                    code_lines.append(f"    output['{m['target_field']}'] = int(record.get('{m['source_field']}', 0))")
                elif m["transformation"] == "cast_to_decimal":
                    code_lines.append(f"    output['{m['target_field']}'] = float(record.get('{m['source_field']}', 0.0))")
                else:
                    code_lines.append(f"    output['{m['target_field']}'] = record.get('{m['source_field']}')  # TODO: {m['transformation']}")
            else:
                code_lines.append(f"    # MANUAL REVIEW REQUIRED: {m['source_field']} -> {m['canonical_type']}")
                code_lines.append(f"    # output['???'] = record.get('{m['source_field']}')")
        code_lines.append("    return output")
        return "\n".join(code_lines)

    def calculate_migration_impact(self, mappings: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate migration metrics."""
        auto = sum(1 for m in mappings if m["auto_mapped"])
        manual = len(mappings) - auto
        return {
            "total_fields": len(mappings),
            "auto_mapped": auto,
            "manual_review": manual,
            "coverage": round(auto / len(mappings) * 100, 1) if mappings else 0,
            "estimated_effort_hours": manual * 2,  # 2 hours per manual field
            "estimated_days": round(manual * 2 / 8, 1),
        }
