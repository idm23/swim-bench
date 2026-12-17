"""Small immutable 3D vectors.

Coordinates are inches in the tower's frame: x points from the tower toward the bench,
y points up, z points sideways (right-handed, so +z is to the swimmer's left when they
lie face down with their head toward the tower). The floor is y = 0 and the post's
centreline is x = z = 0.
"""

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Vec3:
    x: float
    y: float
    z: float

    def __add__(self, other: "Vec3") -> "Vec3":
        return Vec3(self.x + other.x, self.y + other.y, self.z + other.z)

    def __sub__(self, other: "Vec3") -> "Vec3":
        return Vec3(self.x - other.x, self.y - other.y, self.z - other.z)

    def __neg__(self) -> "Vec3":
        return Vec3(-self.x, -self.y, -self.z)

    def scale(self, k: float) -> "Vec3":
        """Multiply every component by a number.

        Parameters
        ----------
        k : float
            Factor; negative values reverse the vector.

        Returns
        -------
        Vec3
            The scaled vector.
        """
        return Vec3(k * self.x, k * self.y, k * self.z)

    def dot(self, other: "Vec3") -> float:
        """Dot product with another vector.

        Parameters
        ----------
        other : Vec3
            Right-hand operand.

        Returns
        -------
        float
            The dot product.
        """
        return self.x * other.x + self.y * other.y + self.z * other.z

    def cross(self, other: "Vec3") -> "Vec3":
        """Right-handed cross product with another vector.

        Parameters
        ----------
        other : Vec3
            Right-hand operand.

        Returns
        -------
        Vec3
            The vector ``self x other``.
        """
        return Vec3(
            self.y * other.z - self.z * other.y,
            self.z * other.x - self.x * other.z,
            self.x * other.y - self.y * other.x,
        )

    def norm(self) -> float:
        """Euclidean length.

        Returns
        -------
        float
            The length, never negative.
        """
        return math.sqrt(self.dot(self))

    def unit(self) -> "Vec3":
        """The vector of length one in the same direction.

        Returns
        -------
        Vec3
            The unit vector.

        Raises
        ------
        ZeroDivisionError
            If the vector has zero length.
        """
        return self.scale(1.0 / self.norm())


DOWN = Vec3(0.0, -1.0, 0.0)
