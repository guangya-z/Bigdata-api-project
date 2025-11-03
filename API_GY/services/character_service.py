import pandas as pd
import os
import logging
import tempfile
import shutil
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class CharacterService:
    def __init__(self, csv_path: str):
        self.csv_path = csv_path
        self._ensure_csv_exists()
    
    def _ensure_csv_exists(self):
        # If the file does not exist, download the CSV file.
        if not os.path.exists(self.csv_path):
            logger.info(f"The file does not exist, download the CSV file....")
            self._download_csv()
    
    def _download_csv(self):
        # download the database from GitHub
        try:
            import requests
            url = "https://raw.githubusercontent.com/gchandra10/filestorage/main/friends_data.csv"
            response = requests.get(url)
            response.raise_for_status()
            
            os.makedirs(os.path.dirname(self.csv_path), exist_ok=True)
            
            with open(self.csv_path, 'wb') as f:
                f.write(response.content)
            logger.info("Successfully downloaded the CSV file.")
        except Exception as e:
            logger.error(f"Faild to downloaded the csv file: {e}")
            # create an empty CSV file to avoid further errors
            empty_df = pd.DataFrame(columns=['id', 'first_name', 'last_name', 'age', 'gender', 'occupation'])
            self._safe_write(empty_df)
    
    def _safe_read(self) -> pd.DataFrame:
        # read the CSV file safely
        try:
            return pd.read_csv(self.csv_path)
        except Exception as e:
            logger.error(f"Failed to read CSV file: {e}")
            return pd.DataFrame()
    
    def _safe_write(self, df: pd.DataFrame) -> bool:
        # Write the CSV file safely
        try:
            # create a temporary file
            temp_file = tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv')
            temp_path = temp_file.name
            
            # write to the temporary file
            df.to_csv(temp_path, index=False)
            temp_file.close()
            
            # Atomic Operation: Rename Temporary File to Replace Original File
            shutil.move(temp_path, self.csv_path)
            logger.info("Successfully wrote to CSV file.")
            return True
        except Exception as e:
            logger.error(f"Failed to write to CSV file: {e}")
            # clean up temporary file if exists
            if os.path.exists(temp_path):
                os.unlink(temp_path)
            return False
    
    def get_characters(self, page: int = 1, per_page: int = 10) -> Dict[str, Any]:
        # abtain paginated character list
        try:
            df = self._safe_read()
            if df.empty:
                return {
                    "data": [],
                    "meta": {
                        "page": page,
                        "per_page": per_page,
                        "total": 0,
                        "total_pages": 0
                    }
                }
            
            # calculate pagination
            total = len(df)
            total_pages = (total + per_page - 1) // per_page
            start_idx = (page - 1) * per_page
            end_idx = start_idx + per_page
            
            # get paginated data
            page_data = df.iloc[start_idx:end_idx]
            
            return {
                "data": page_data.to_dict('records'),
                "meta": {
                    "page": page,
                    "per_page": per_page,
                    "total": total,
                    "total_pages": total_pages
                }
            }
        except Exception as e:
            logger.error(f"Failed to retrieve the list of roles: {e}")
            raise
    
    def search_characters(self, first_name: Optional[str] = None, last_name: Optional[str] = None) -> Dict[str, Any]:
        # search characters 
        try:
            df = self._safe_read()
            if df.empty:
                return {"data": []}
            
            # Build search mask
            mask = pd.Series([True] * len(df))
            
            if first_name:
                mask = mask & df['first_name'].str.contains(first_name, case=False, na=False)
            if last_name:
                mask = mask & df['last_name'].str.contains(last_name, case=False, na=False)
            
            results = df[mask]
            
            return {
                "data": results.to_dict('records'),
                "meta": {
                    "total_results": len(results)
                }
            }
        except Exception as e:
            logger.error(f"Failed to search roles: {e}")
            raise
    
    def update_character(self, character_id: int, update_data: Dict[str, Any]) -> bool:
        # update character information
        try:
            df = self._safe_read()
            if df.empty:
                logger.warning(f"Attempting to update a non-existent character ID: {character_id}")
                return False
            
            # search for the character
            character_idx = df[df['id'] == character_id].index
            if len(character_idx) == 0:
                logger.warning(f"character ID {character_id} not exist")
                return False
            
            # update data
            for key, value in update_data.items():
                if key in df.columns and key != 'id':  # protect the id field
                    df.loc[character_idx, key] = value
            
            # save updates
            success = self._safe_write(df)
            if success:
                logger.info(f"character ID {character_id} updated successfully")
            return success
            
        except Exception as e:
            logger.error(f"Failed to update the character: {e}")
            return False
    
    def delete_character(self, character_id: int) -> bool:
        # delete character
        try:
            df = self._safe_read()
            if df.empty:
                logger.warning(f"Attempt to delete a non-existent character ID: {character_id}")
                return False
            
            # check if character exists
            if character_id not in df['id'].values:
                logger.warning(f"character ID {character_id} not exist")
                return False
            
            # delete character
            df = df[df['id'] != character_id]
            
            # save changes
            success = self._safe_write(df)
            if success:
                logger.info(f"character ID {character_id} successfully deleted")
            return success
            
        except Exception as e:
            logger.error(f"Failed to delete character: {e}")
            return False
    
    def get_character_by_id(self, character_id: int) -> Optional[Dict[str, Any]]:
        # Abtain character by ID
        try:
            df = self._safe_read()
            if df.empty:
                return None
            
            character = df[df['id'] == character_id]
            if character.empty:
                return None
            
            return character.iloc[0].to_dict()
        except Exception as e:
            logger.error(f"Failed to abtain character: {e}")
            return None