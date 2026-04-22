// backend/proximity_algorithm.js
/**
 * Nearest-volunteer calculation using Euclidean distance on SVG map coordinates.
 * Step 3.5 deliverable.
 */

/**
 * Calculate Euclidean distance between two points.
 * @param {{x: number, y: number}} a
 * @param {{x: number, y: number}} b
 * @returns {number}
 */
function euclideanDistance(a, b) {
    return Math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2);
}

/**
 * Find the nearest available volunteer to a given alert zone centroid.
 * @param {{x: number, y: number}} alertPosition - Centre of the alert zone on the SVG map.
 * @param {Array<{id: number, x: number, y: number, busy: boolean}>} volunteers
 * @returns {{id: number, x: number, y: number, distance: number} | null}
 */
function findNearestVolunteer(alertPosition, volunteers) {
    const available = volunteers.filter(v => !v.busy);
    if (available.length === 0) return null;

    let nearest = null;
    let minDist = Infinity;

    for (const vol of available) {
        const dist = euclideanDistance(alertPosition, vol);
        if (dist < minDist) {
            minDist = dist;
            nearest = { ...vol, distance: Math.round(dist * 100) / 100 };
        }
    }
    return nearest;
}

module.exports = { euclideanDistance, findNearestVolunteer };
