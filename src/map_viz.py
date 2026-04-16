"""
Geographic Visualization Module
Creates interactive maps showing facility capabilities and medical deserts
"""
import folium
from folium import plugins
import pandas as pd
from typing import List, Dict

# Mock coordinates for demonstration (in real scenario, use actual GPS data)
SERVICE_LOCATIONS = {
    'emergency': [(5.6037, -0.1870), (5.6137, -0.1970), (5.5937, -0.1770), (5.6237, -0.2070)],
    'surgery': [(5.6100, -0.1900), (5.6000, -0.1800), (5.6200, -0.2000)],
    'general_medicine': [(5.6050, -0.1850), (5.6150, -0.1950), (5.5950, -0.1750), (5.6250, -0.2050), (5.6350, -0.2150)],
    'ICU': [(5.6080, -0.1880), (5.6180, -0.1980), (5.5980, -0.1780)]
}

def get_color_by_severity(severity_score: float) -> str:
    """Return color based on severity score"""
    if severity_score >= 70:
        return 'red'
    elif severity_score >= 50:
        return 'orange'
    elif severity_score >= 30:
        return 'yellow'
    else:
        return 'green'

def get_color_by_infrastructure(infra_score: float) -> str:
    """Return color based on infrastructure score"""
    if infra_score >= 75:
        return 'green'
    elif infra_score >= 50:
        return 'yellow'
    elif infra_score >= 25:
        return 'orange'
    else:
        return 'red'

def create_facility_map(df: pd.DataFrame, gaps: List[Dict], anomalies: List[Dict]) -> folium.Map:
    """
    Create interactive map showing facilities, capabilities, and gaps
    """
    # Center map on Accra, Ghana
    m = folium.Map(
        location=[5.6037, -0.1870],
        zoom_start=12,
        tiles='OpenStreetMap'
    )
    
    # Add title
    title_html = '''
    <div style="position: fixed; 
                top: 10px; left: 50px; width: 400px; height: 90px; 
                background-color: white; border:2px solid grey; z-index:9999; 
                font-size:14px; padding: 10px">
    <h4>MedMap AI - Healthcare Facility Intelligence</h4>
    <p><span style="color:green">●</span> High Capacity | 
       <span style="color:yellow">●</span> Medium Capacity | 
       <span style="color:orange">●</span> Low Capacity | 
       <span style="color:red">●</span> Critical Gap</p>
    </div>
    '''
    m.get_root().html.add_child(folium.Element(title_html))
    
    # Group data by service
    service_groups = df.groupby('service')
    
    # Create feature groups for each service type
    for service_name, group in service_groups:
        feature_group = folium.FeatureGroup(name=service_name.replace('_', ' ').title())
        
        # Get locations for this service
        locations = SERVICE_LOCATIONS.get(service_name, [(5.6037, -0.1870)])
        
        # Add markers for each facility
        for idx, (_, row) in enumerate(group.iterrows()):
            if idx >= len(locations):
                break
            
            lat, lon = locations[idx % len(locations)]
            # Add slight variation to avoid overlap
            lat += (idx // len(locations)) * 0.01
            lon += (idx // len(locations)) * 0.01
            
            # Calculate metrics
            refusal_rate = (row['patients_refused'] / row['patients_request'] * 100) if row['patients_request'] > 0 else 0
            capacity_utilization = (row['patients_admitted'] / row['available_beds'] * 100) if row['available_beds'] > 0 else 0
            
            # Determine color based on refusal rate
            if refusal_rate > 50:
                color = 'red'
                status = 'CRITICAL'
            elif refusal_rate > 30:
                color = 'orange'
                status = 'HIGH LOAD'
            elif refusal_rate > 15:
                color = 'yellow'
                status = 'MODERATE'
            else:
                color = 'green'
                status = 'GOOD'
            
            # Create popup content
            popup_html = f"""
            <div style="width: 250px">
                <h4>{service_name.replace('_', ' ').title()} Service</h4>
                <b>Week {int(row['week'])}, Month {row['month']}</b><br><br>
                
                <b>Status:</b> <span style="color:{color}">{status}</span><br>
                <b>Available Beds:</b> {int(row['available_beds'])}<br>
                <b>Patients Requested:</b> {int(row['patients_request'])}<br>
                <b>Patients Admitted:</b> {int(row['patients_admitted'])}<br>
                <b>Patients Refused:</b> {int(row['patients_refused'])}<br>
                <b>Refusal Rate:</b> {refusal_rate:.1f}%<br>
                <b>Capacity Utilization:</b> {capacity_utilization:.1f}%<br><br>
                
                <b>Patient Satisfaction:</b> {row['patient_satisfaction']:.0f}%<br>
                <b>Staff Morale:</b> {row['staff_morale']:.0f}%<br>
                <b>Events:</b> {row['event']}<br>
            </div>
            """
            
            # Add marker
            folium.CircleMarker(
                location=[lat, lon],
                radius=8,
                popup=folium.Popup(popup_html, max_width=300),
                color=color,
                fill=True,
                fillColor=color,
                fillOpacity=0.7,
                weight=2
            ).add_to(feature_group)
        
        feature_group.add_to(m)
    
    # Add heatmap for high-refusal areas
    heat_data = []
    for service_name, group in service_groups:
        locations = SERVICE_LOCATIONS.get(service_name, [(5.6037, -0.1870)])
        for idx, (_, row) in enumerate(group.iterrows()):
            if idx >= len(locations):
                break
            lat, lon = locations[idx % len(locations)]
            lat += (idx // len(locations)) * 0.01
            lon += (idx // len(locations)) * 0.01
            
            # Weight by refusal rate
            weight = row['patients_refused'] / 10
            heat_data.append([lat, lon, weight])
    
    # Add heatmap layer
    if heat_data:
        heatmap = plugins.HeatMap(
            heat_data,
            name='Patient Refusal Heatmap',
            min_opacity=0.3,
            radius=15,
            blur=20,
            gradient={0.4: 'blue', 0.6: 'yellow', 0.8: 'orange', 1.0: 'red'}
        )
        m.add_child(heatmap)
    
    # Add layer control
    folium.LayerControl().add_to(m)
    
    return m

def create_gap_analysis_map(gaps: List[Dict]) -> folium.Map:
    """
    Create map focused on service gaps and medical deserts
    """
    m = folium.Map(
        location=[5.6037, -0.1870],
        zoom_start=11,
        tiles='OpenStreetMap'
    )
    
    # Add title
    title_html = '''
    <div style="position: fixed; 
                top: 10px; left: 50px; width: 350px; height: 70px; 
                background-color: white; border:2px solid grey; z-index:9999; 
                font-size:14px; padding: 10px">
    <h4>Medical Desert Analysis</h4>
    <p>Red zones indicate critical service gaps</p>
    </div>
    '''
    m.get_root().html.add_child(folium.Element(title_html))
    
    # Add markers for each gap
    for idx, gap in enumerate(gaps):
        service = gap['service']
        locations = SERVICE_LOCATIONS.get(service, [(5.6037, -0.1870)])
        
        # Use first location for this service
        lat, lon = locations[0]
        lat += idx * 0.02  # Spread out markers
        
        color = 'red' if gap['severity'] == 'CRITICAL' else 'orange'
        
        popup_html = f"""
        <div style="width: 250px">
            <h4 style="color:{color}">⚠️ {gap['severity']} GAP</h4>
            <b>Service:</b> {service.replace('_', ' ').title()}<br>
            <b>Issue:</b> {gap['issue']}<br>
            <b>Refusal Rate:</b> {gap['refusal_rate']}%<br>
            <b>Total Patients Refused:</b> {gap['total_refused']}<br>
            <b>Severity Score:</b> {gap['severity_score']:.1f}/100<br>
        </div>
        """
        
        folium.Marker(
            location=[lat, lon],
            popup=folium.Popup(popup_html, max_width=300),
            icon=folium.Icon(color=color, icon='exclamation-triangle', prefix='fa')
        ).add_to(m)
        
        # Add circle to show affected area
        folium.Circle(
            location=[lat, lon],
            radius=gap['severity_score'] * 50,  # Radius based on severity
            color=color,
            fill=True,
            fillOpacity=0.2,
            popup=f"{service} - {gap['severity']} gap"
        ).add_to(m)
    
    return m
