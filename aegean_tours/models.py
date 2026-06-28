"""
aegean_tours.models
===================
Data model for a single customer's transport preferences.
"""


class Customer:
    """
    Represents one tour-operator customer's preferred island-hop preferences.

    Attributes
    ----------
    airborne_hop : int or None
        The single hop index this customer wants to be *airborne*, or ``None``
        if the customer has no airborne preference.
    by_sea_hops : frozenset[int]
        All hop indices this customer wants to be *by-sea*.

    Notes
    -----
    Per the specification, a customer has **at most one** airborne preference
    and **at least one** total preference.
    """

    def __init__(self, airborne_hop: int | None, by_sea_hops):
        """
        Parameters
        ----------
        airborne_hop : int or None
        by_sea_hops  : iterable[int]
        """
        self.airborne_hop: int | None = airborne_hop
        self.by_sea_hops: frozenset = frozenset(by_sea_hops)

    def __repr__(self) -> str:
        return (
            f"Customer(airborne_hop={self.airborne_hop!r}, "
            f"by_sea_hops={set(self.by_sea_hops)!r})"
        )

