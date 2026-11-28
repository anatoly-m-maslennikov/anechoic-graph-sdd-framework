"""Native query template and result behavior cases."""

from ._native_query_behavior_ticket import TicketCases
from ._native_query_behavior_query import QueryCases
from ._native_query_behavior_inventory import InventoryCases
from ._native_query_behavior_tree import TreeCases
from ._native_query_behavior_component import ComponentCases


class NativeQueryBehaviorCases(
    TicketCases, QueryCases, InventoryCases, TreeCases, ComponentCases
):
    pass
