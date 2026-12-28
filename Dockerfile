FROM php:8.2-apache

RUN docker-php-ext-install mysqli pdo pdo_mysql && docker-php-ext-enable mysqli

WORKDIR /var/www/html
COPY wrs/ /var/www/html/

EXPOSE 80
