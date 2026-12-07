import logging

class GetLogger :

    _logger = None
    initialised = False
    
    def _initialise(self) -> None:
        if not self._logger:
           self._logger = logging.getLogger(name="Filter job")
           self._logger.setLevel(level= logging.INFO)
           self._logger.addHandler(logging.StreamHandler())
           self.initialised = True
    
    def getLog(self) -> logging.Logger | None :
        if not self.initialised:
            self._initialise()
        
        return self._logger if self._logger else None

