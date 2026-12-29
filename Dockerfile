FROM php:8.2-apache

RUN docker-php-ext-install mysqli pdo pdo_mysql \
    && pecl install redis \
    && docker-php-ext-enable mysqli redis

RUN { \
    echo "session.save_handler = redis"; \
    echo "session.save_path = \"tcp://redis:6379\""; \
    echo "session.cookie_httponly = 1"; \
    echo "session.cookie_samesite = Lax"; \
} > /usr/local/etc/php/conf.d/sessions.ini

WORKDIR /var/www/html
COPY wrs/ /var/www/html/

EXPOSE 80
