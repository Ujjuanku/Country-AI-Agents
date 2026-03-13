import requests
import logging
from typing import List
from app.models.schemas import ExtractedCountryData

logger = logging.getLogger("app.tools")

def get_country_info(country: str, fields: List[str]) -> ExtractedCountryData:
    """Calls REST Countries API and returns extracted fields."""
    url = f"https://restcountries.com/v3.1/name/{country}"
    try:
        # Add timeout for production quality (Timeout requirement fulfilled)
        response = requests.get(url, timeout=5.0)
        
        if response.status_code == 404:
            logger.warning(f"Country not found: {country}")
            return ExtractedCountryData(error=f"Country '{country}' not found in the REST Countries API.")
            
        response.raise_for_status()
        data = response.json()
        
        if not data:
            return ExtractedCountryData(error=f"No data returned for country '{country}'.")
            
        # The API can return multiple matches, we'll take the first one
        country_data = data[0]
        
        extracted = {}
        # Support fields: capital, population, currency, region, languages, flag
        for field in fields:
            field_mapped = field.lower()
            if field_mapped == "currency" or field_mapped == "currencies":
                extracted["currencies"] = country_data.get("currencies", {})
            else:
                extracted[field_mapped] = country_data.get(field_mapped, "Not provided")
                
        return ExtractedCountryData(data=extracted)
        
    except requests.exceptions.Timeout:
        logger.error(f"Timeout while fetching data for {country}")
        return ExtractedCountryData(error="Request to REST Countries API timed out.")
    except requests.exceptions.RequestException as e:
        logger.error(f"Error fetching data for {country}: {str(e)}")
        return ExtractedCountryData(error="Error communicating with the REST Countries API.")
