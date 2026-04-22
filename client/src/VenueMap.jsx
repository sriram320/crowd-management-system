// client/src/VenueMap.jsx
import React from 'react';
import venueMap from './venue.svg';
import VolunteerDots from './VolunteerDots';
import './index.css';

function VenueMap({ alerts }) {
    // For demo, we just render the SVG and overlay volunteer dots.
    // In a full implementation, alerts could highlight zones.
    return (
        <div className="venue-map-container">
            <img src={venueMap} alt="Venue Map" className="venue-map" />
            <VolunteerDots />
        </div>
    );
}

export default VenueMap;
