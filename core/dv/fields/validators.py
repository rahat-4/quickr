
import re
from utils.exceptions.validation import ValidationError
from pytz import timezone as pytz_timezone
from datetime import datetime, time



class Validator:
    def __init__(self, message):
        self.message = message

    def __call__(self, value):
        return True


'''
Title: data validators
Author: Shabrina Shara
Datetime: 22-09-2024 11:51 AM
dependencies: 
'''

class ChoiceValidator(Validator):
    def __init__(self, choices):
        self.choices = choices

    def __call__(self, value):
        if value is None or value == "":
            raise ValidationError("Value cannot be empty.")
        if value not in self.choices:
            raise ValidationError(f"Value must be one of the following: {', '.join(self.choices)}.")


class Range(Validator):
    def __init__(self, min_value=None, max_value=None):
        message = []
        if min_value is not None:
            message.append(f"Value must be at least {min_value}.")
        if max_value is not None:
            message.append(f"Value must be at most {max_value}.")
        self.message = " ".join(message)
        self.min_value = min_value
        self.max_value = max_value

    def __call__(self, value):
        if self.min_value is not None and value < self.min_value:
            raise ValueError(self.message)
        if self.max_value is not None and value > self.max_value:
            raise ValueError(self.message)


class Regex(Validator):
    def __init__(self, pattern, message=None):
        self.pattern = pattern
        self.message = message or "Value does not match the required pattern."

    def __call__(self, value):
        if not re.match(self.pattern, value):
            raise ValueError(self.message)


class EmailValidator(Validator):
    def __init__(self, blacklist_domains=None, whitelist_domains=None, ipv6_address=False, ipv4_address=False, simple_host=False, rfc_1034=False, rfc_2782=False):
        super().__init__("Invalid email")
        self.blacklist_domains = blacklist_domains or []
        self.whitelist_domains = whitelist_domains or []
        self.ipv6_address = ipv6_address
        self.ipv4_address = ipv4_address
        self.simple_host = simple_host
        self.rfc_1034 = rfc_1034
        self.rfc_2782 = rfc_2782

    def __call__(self, value):
        if not value:
            return  

        if value.count("@") != 1:
            raise ValueError("Invalid email format.")

        # Split the email into username and domain parts
        username_part, domain_part = value.rsplit("@", 1)

        # Check length limits for email parts
        if len(username_part) > 64 or len(domain_part) > 253:
            raise ValueError("Email exceeds allowed length limits.")

        if self.ipv6_address or self.ipv4_address:
            if domain_part.startswith("[") and domain_part.endswith("]"):
                domain_part = domain_part.lstrip("[").rstrip("]")
            else:
                raise ValueError("Invalid email domain format for IP address.")

        # Perform domain checks with blacklist and whitelist
        if self.blacklist_domains and domain_part in self.blacklist_domains:
            raise ValueError(f"The domain '{domain_part}' is blacklisted.")
        if self.whitelist_domains and domain_part not in self.whitelist_domains:
            raise ValueError(f"The domain '{domain_part}' is not whitelisted.")
        
        valid_domain = self.validate_domain(domain_part)
        if not valid_domain:
            raise ValueError(f"'{domain_part}' is not a valid domain.")

        # Validate the username part using standard email rules
        if not re.match(r"(^[-!#$%&'*+/=?^_`{}|~0-9A-Z]+(\.[-!#$%&'*+/=?^_`{}|~0-9A-Z]+)*$"
                        + r'|^"([\001-\010\013\014\016-\037!#-\[\]-\177]|\\[\001-\011\013\014\016-\177])*"$)', 
                        username_part, re.IGNORECASE):
            raise ValueError(f"'{username_part}' is not a valid username part of the email.")

    def validate_domain(self, domain):
        if self.simple_host:
            # Allow simple hostnames without TLDs
            return re.match(r"^[a-zA-Z0-9-]+$", domain)
        if self.rfc_1034:
            # Validate as per RFC 1034
            return re.match(r"^[a-zA-Z0-9.-]+$", domain)
        if self.rfc_2782:
            # Validate as per RFC 2782 (SRV records)
            return re.match(r"^_[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", domain)

        # Default domain validation (basic hostname)
        return re.match(r"^[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", domain)
    



class UrlValidator(Validator):
    def __init__(self, blacklist_domains=None, whitelist_domains=None):
        super().__init__("Invalid URL")
        self.blacklist_domains = blacklist_domains or []
        self.whitelist_domains = whitelist_domains or []

    def __call__(self, value):
        if not value:
            raise ValueError("URL cannot be empty.")
        
        # Validate URL format
        if not value.startswith(("http://", "https://")):
            raise ValueError("URL must start with http:// or https://")
        
        # Domain checks
        domain = value.split('/')[2]  # Extract domain from URL
        if self.blacklist_domains and domain in self.blacklist_domains:
            raise ValueError(f"The domain '{domain}' is blacklisted.")
        if self.whitelist_domains and domain not in self.whitelist_domains:
            raise ValueError(f"The domain '{domain}' is not whitelisted.")



class PhoneNumberValidator(Validator):
    def __init__(self, country_code=None, min_length=None, max_length=None):
        self.country_code = country_code or ''
        self.min_length = min_length
        self.max_length = max_length

    def __call__(self, value):
        if not isinstance(value, str):
            raise ValueError("Phone number must be a string.")

        if self.country_code and not value.startswith(self.country_code):
            raise ValueError(f"Phone number must start with {self.country_code}.")

        number_length = len(value) - len(self.country_code)

        if self.min_length is not None and number_length < self.min_length:
            raise ValueError(f"Phone number must be at least {self.min_length} digits long (excluding country code).")

        if self.max_length is not None and number_length > self.max_length:
            raise ValueError(f"Phone number must be at most {self.max_length} digits long (excluding country code).")

        if not value[len(self.country_code):].isdigit():
            raise ValueError("Phone number must contain only digits after the country code.")


class DateTimeValidator(Validator):
    def __init__(
        self,
        timezone=False,
        date_only=False,
        time_only=False,
        not_past=False,
        not_future=False,
        formats=None  
    ):
        self.timezone = timezone
        self.date_only = date_only
        self.time_only = time_only
        self.not_past = not_past
        self.not_future = not_future
        self.formats = formats or ["%Y-%m-%dT%H:%M:%S", "%Y-%m-%d", "%d/%m/%Y", "%m-%d-%Y"]  # Default formats

    def __call__(self, value):
        
        if isinstance(value, str):
            if self.time_only:
                if 'T' in value or '-' in value or '/' in value:
                    raise ValueError("Only time part is allowed.")

                try:
                    parsed_value = time.fromisoformat(value)
                except ValueError:
                    raise ValueError(f"Invalid time format: {value}")

                return parsed_value

            parsed_value = None
            for fmt in self.formats:
                try:
                    parsed_value = datetime.strptime(value, fmt)
                    break
                except ValueError:
                    continue
            
            if not parsed_value:
                raise ValueError(f"Invalid date-time format: {value}")

            if self.date_only:
                if not re.match(r'^\d{4}-\d{2}-\d{2}$', value):
                    raise ValueError("Only date part is allowed.")
                return parsed_value.date()

            if not self.time_only and not self.date_only:
                now = datetime.now()
                
                if self.not_past and parsed_value < now:
                    raise ValueError("Date cannot be in the past.")
                if self.not_future and parsed_value > now:
                    raise ValueError("Date cannot be in the future.")
        else:
            raise ValueError("Expected a date-time string.")
        
        return parsed_value



class PasswordValidator(Validator):
    def __init__(self, min_length=8, max_length=128, require_uppercase=True, 
                 require_lowercase=True, require_numbers=True, require_special=True):
        super().__init__("Invalid password")
        self.min_length = min_length
        self.max_length = max_length
        self.require_uppercase = require_uppercase
        self.require_lowercase = require_lowercase
        self.require_numbers = require_numbers
        self.require_special = require_special

    def __call__(self, value):
        errors = []
        
        # Length validation
        if len(value) < self.min_length:
            errors.append(f"Password must be at least {self.min_length} characters long.")
        if len(value) > self.max_length:
            errors.append(f"Password must be at most {self.max_length} characters long.")
        
        # Complexity validation
        if self.require_uppercase and not re.search(r"[A-Z]", value):
            errors.append("Password must contain at least one uppercase letter.")
        if self.require_lowercase and not re.search(r"[a-z]", value):
            errors.append("Password must contain at least one lowercase letter.")
        if self.require_numbers and not re.search(r"\d", value):
            errors.append("Password must contain at least one number.")
        if self.require_special and not re.search(r"[@$!%*?&#]", value):
            errors.append("Password must contain at least one special character (@$!%*?&#).")

        if errors:
            raise ValueError(errors)
