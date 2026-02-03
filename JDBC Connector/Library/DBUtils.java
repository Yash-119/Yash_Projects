import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;

public class DBUtils {
    private static final String URL = "jdbc:mysql://localhost:3306/journal_subscription";
    private static final String USER = "root";
    private static final String PASSWORD = "yash119"; // Replace with your MySQL password

    private Connection getConnection() throws SQLException {
        return DriverManager.getConnection(URL, USER, PASSWORD);
    }

    // Person CRUD Operations
    public void createPerson(String ssn, String name, String address) {
        String sql = "INSERT INTO Person (SSN, name, address) VALUES (?, ?, ?)";
        try (Connection conn = getConnection();
             PreparedStatement pstmt = conn.prepareStatement(sql)) {
            pstmt.setString(1, ssn);
            pstmt.setString(2, name);
            pstmt.setString(3, address);
            pstmt.executeUpdate();
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }

    public List<String> getAllPersons() {
        List<String> persons = new ArrayList<>();
        String sql = "SELECT * FROM Person";
        try (Connection conn = getConnection();
             PreparedStatement pstmt = conn.prepareStatement(sql);
             ResultSet rs = pstmt.executeQuery()) {
            while (rs.next()) {
                persons.add("SSN: " + rs.getString("SSN") + ", Name: " + rs.getString("name") + ", Address: " + rs.getString("address"));
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
        return persons;
    }

    public void updatePerson(String ssn, String name, String address) {
        String sql = "UPDATE Person SET name = ?, address = ? WHERE SSN = ?";
        try (Connection conn = getConnection();
             PreparedStatement pstmt = conn.prepareStatement(sql)) {
            pstmt.setString(1, name);
            pstmt.setString(2, address);
            pstmt.setString(3, ssn);
            pstmt.executeUpdate();
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }

    public void deletePerson(String ssn) {
        String sql = "DELETE FROM Person WHERE SSN = ?";
        try (Connection conn = getConnection();
             PreparedStatement pstmt = conn.prepareStatement(sql)) {
            pstmt.setString(1, ssn);
            pstmt.executeUpdate();
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }

    // Journal CRUD Operations
    public void createJournal(String isbn, String title) {
        String sql = "INSERT INTO Journal (ISBN, title) VALUES (?, ?)";
        try (Connection conn = getConnection();
             PreparedStatement pstmt = conn.prepareStatement(sql)) {
            pstmt.setString(1, isbn);
            pstmt.setString(2, title);
            pstmt.executeUpdate();
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }

    public List<String> getAllJournals() {
        List<String> journals = new ArrayList<>();
        String sql = "SELECT * FROM Journal";
        try (Connection conn = getConnection();
             PreparedStatement pstmt = conn.prepareStatement(sql);
             ResultSet rs = pstmt.executeQuery()) {
            while (rs.next()) {
                journals.add("ISBN: " + rs.getString("ISBN") + ", Title: " + rs.getString("title"));
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
        return journals;
    }

    public void updateJournal(String isbn, String title) {
        String sql = "UPDATE Journal SET title = ? WHERE ISBN = ?";
        try (Connection conn = getConnection();
             PreparedStatement pstmt = conn.prepareStatement(sql)) {
            pstmt.setString(1, title);
            pstmt.setString(2, isbn);
            pstmt.executeUpdate();
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }

    public void deleteJournal(String isbn) {
        String sql = "DELETE FROM Journal WHERE ISBN = ?";
        try (Connection conn = getConnection();
             PreparedStatement pstmt = conn.prepareStatement(sql)) {
            pstmt.setString(1, isbn);
            pstmt.executeUpdate();
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }

    // Subscription CRUD Operations
    public void createSubscription(String ssn, String isbn, String initialDate, String terminationDate) {
        String sql = "INSERT INTO Subscription (SSN, journal_ISBN, initial_date, termination_date) VALUES (?, ?, ?, ?)";
        try (Connection conn = getConnection();
             PreparedStatement pstmt = conn.prepareStatement(sql)) {
            pstmt.setString(1, ssn);
            pstmt.setString(2, isbn);
            pstmt.setString(3, initialDate);
            pstmt.setString(4, terminationDate);
            pstmt.executeUpdate();
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }

    public List<String> getAllSubscriptions() {
        List<String> subscriptions = new ArrayList<>();
        String sql = "SELECT * FROM Subscription";
        try (Connection conn = getConnection();
             PreparedStatement pstmt = conn.prepareStatement(sql);
             ResultSet rs = pstmt.executeQuery()) {
            while (rs.next()) {
                subscriptions.add("SSN: " + rs.getString("SSN") + ", ISBN: " + rs.getString("journal_ISBN") +
                        ", Initial Date: " + rs.getString("initial_date") + ", Termination Date: " + rs.getString("termination_date"));
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
        return subscriptions;
    }

    public void updateSubscription(String ssn, String isbn, String initialDate, String terminationDate) {
        String sql = "UPDATE Subscription SET initial_date = ?, termination_date = ? WHERE SSN = ? AND journal_ISBN = ?";
        try (Connection conn = getConnection();
             PreparedStatement pstmt = conn.prepareStatement(sql)) {
            pstmt.setString(1, initialDate);
            pstmt.setString(2, terminationDate);
            pstmt.setString(3, ssn);
            pstmt.setString(4, isbn);
            pstmt.executeUpdate();
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }

    public void deleteSubscription(String ssn, String isbn) {
        String sql = "DELETE FROM Subscription WHERE SSN = ? AND journal_ISBN = ?";
        try (Connection conn = getConnection();
             PreparedStatement pstmt = conn.prepareStatement(sql)) {
            pstmt.setString(1, ssn);
            pstmt.setString(2, isbn);
            pstmt.executeUpdate();
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }
}