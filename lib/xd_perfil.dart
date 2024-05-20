import 'package:flutter/material.dart';
import 'xd_inicio.dart'; // Import the xd_inicio.dart file

class ProfileScreen extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Stack(
        children: [
          Container(
            padding: EdgeInsets.all(20),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: <Widget>[
                SizedBox(height: 200),
                Text(
                  'Dato Nombre',
                  style: TextStyle(
                    fontSize: 35,
                    fontFamily: 'Poppins',
                  ),
                ),
                SizedBox(height: 5),
                Text(
                  'Dato Apellido',
                  style: TextStyle(
                    fontSize: 16,
                    fontFamily: 'Poppins',
                  ),
                ),
                SizedBox(height: 5),
                Text(
                  'Dato DNI',
                  style: TextStyle(
                    fontSize: 16,
                    fontFamily: 'Poppins',
                  ),
                ),
                SizedBox(height: 15),
                Container(
                  decoration: BoxDecoration(
                    color: Color(0xffededed),
                    borderRadius: BorderRadius.circular(5),
                  ),
                  padding: EdgeInsets.symmetric(horizontal: 10, vertical: 5),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      SizedBox(height: 15),
                      Row(
                        children: [
                          Icon(Icons.calendar_today, size: 20, color: Colors.black),
                          SizedBox(width: 10),
                          Text(
                            'Dato Fecha',
                            style: TextStyle(
                              fontSize: 16,
                              fontFamily: 'PoppinsLight',
                              color: Colors.black,
                            ),
                          ),
                        ],
                      ),
                      SizedBox(height: 15),
                      Row(
                        children: [
                          Icon(Icons.location_on, size: 20, color: Colors.black),
                          SizedBox(width: 10),
                          Text(
                            'Dato Hogar',
                            style: TextStyle(
                              fontSize: 16,
                              fontFamily: 'PoppinsLight',
                              color: Colors.black,
                            ),
                          ),
                        ],
                      ),
                      SizedBox(height: 15),
                      Row(
                        children: [
                          Icon(Icons.person, size: 20, color: Colors.black),
                          SizedBox(width: 10),
                          Text(
                            'Dato Rol',
                            style: TextStyle(
                              fontSize: 16,
                              fontFamily: 'PoppinsLight',
                              color: Colors.black,
                            ),
                          ),
                        ],
                      ),
                    ],
                  ),
                ),
              ],
            ),
          ),
          Positioned(
            top: 8,
            left: 25,
            child: InkWell(
              onTap: () {
                Navigator.pushNamed(context, '/inicio');
              },
              child: Text(
                "<",
                style: TextStyle(
                  fontSize: 40,
                  fontFamily: 'Poppins',
                  color: const Color(0xff2d3f69),
                ),
              ),
            ),
          ),
          Positioned(
            top: 20,
            right: 25,
            child: InkWell(
              onTap: () {
                Navigator.pushNamed(context, '/inicio');
              },
              child: Icon(
                Icons.edit,
                size: 24,
                color: const Color(0xff2d3f69),
              ),
            ),
          ),
        ],
      ),
    );
  }
}